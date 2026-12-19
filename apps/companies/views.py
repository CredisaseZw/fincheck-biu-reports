from apps.utils.base_viewset import BaseAuthJSONViewSet
from .models import (
    Company,
    CompanyManagement,
)
from rest_framework.permissions import IsAuthenticated
from apps.utils.api_key_authentication import APIKeyAuthentication
from .serializers import (
    CompanyCreateSerializer,
    CompanyListSerializer,
    CompanySerializer,
    ClientCompanySerializer,
    CompanyUpdateSerializer,
    CompanyManagementMemberWriteSerializer,
    GeneralCompanyDetailsSerializer,
    serialize_company_management,
)
from rest_framework.viewsets import GenericViewSet
from django.http import Http404
from django.db.models import Q
from rest_framework.exceptions import ValidationError
from django.db.models import ProtectedError
from rest_framework.response import Response
from rest_framework.request import Request
from rest_framework import status as STATUS
from apps.users.models import User
from apps.directors.models import CompanyDirector
from apps.utils.helpers import validate_serializer
from apps.directors.serializers import CompanyDirectorsSerializer, CompanySecretaryNoCompanyWriteSerializer, CompanySecretaryNoCompanyReadSerializer
from apps.directors.models import CompanySecretary
from apps.individuals.models import Individuals
from apps.individuals.serializers import IndividualDirectorSerializer
from rest_framework.decorators import action
from django.db import transaction
from django_filters.rest_framework import DjangoFilterBackend
from apps.utils.filters import CompanySearchFilter
from apps.shareholding.models import CompanyShareholding, Shareholder
from apps.shareholding.serializers import (
    CompanyShareholdingWriteSerializer,
    ShareholdingsSerializers,
    ShareholderWriteSerializer
)
from django.db.models import Prefetch
from rest_framework.throttling import UserRateThrottle
import logging

logger = logging.getLogger(__name__)

class CompaniesViewSet(BaseAuthJSONViewSet):
    filterset_fields = ["refer_type"]
    filter_backends = [ DjangoFilterBackend ]
    filterset_class = CompanySearchFilter
    ordering_fields = ["created_at", "registered_name", "trading_name"]

    def get_queryset(self):
        base = Company.objects.filter(is_deleted=False)

        if self.action == "retrieve":
            return base.select_related(
                "structure", "operations", "overview", "shareholdings", "updated_by"
            ).prefetch_related(
                "claims", "absconders", "court_judgements", "insolvency_records",
                "public_information", "banker_accounts", "trade_references",
                "financials", "registration_accounts", "professional_partners",
                "shareholdings__shareholders",
                Prefetch("directors", queryset=CompanyDirector.objects.select_related("individual")),
                Prefetch("secretary_appointments", queryset=CompanySecretary.objects.select_related("secretary")),
                Prefetch(
                    "management",
                    queryset=CompanyManagement.objects.select_related(
                        "individual"
                    ).prefetch_related(
                        Prefetch(
                            "individual__directorships",
                            queryset=CompanyDirector.objects.select_related("company"),
                        )
                    ),
                ),
            )

        return base

    def get_serializer_class(self):
        if self.action == "list":
            return CompanyListSerializer
        elif self.action == "create":
            return CompanyCreateSerializer
        elif self.action in [ "update", "partial_update"]:
            return CompanyUpdateSerializer
        if self.request.user.is_staff:
            return CompanySerializer
        return ClientCompanySerializer
    
    def create(self, request, *args, **kwargs):
        user:User = request.user
        if not user.is_staff:
            return Response({
                "error" : "Access error."
            }, status=STATUS.HTTP_403_FORBIDDEN)
        return super().create(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        user: User = request.user
        if not user.is_staff:
            return Response({
                "error": "Access error."
            }, status=STATUS.HTTP_403_FORBIDDEN)

        instance = self.get_object()
        try:
            instance.delete()
        except ProtectedError as e:
            return Response({
                "error": str(e)
            }, status=STATUS.HTTP_400_BAD_REQUEST)

        return Response(status=STATUS.HTTP_204_NO_CONTENT)
                
    def partial_update(self, request, *args, **kwargs):
        user:User = request.user
        if not user.is_staff:
            return Response({
                "error" : "Access error."
            }, status=STATUS.HTTP_403_FORBIDDEN)
        return super().partial_update(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        user:User = request.user
        if not user.is_staff:
            return Response({
                "error" : "Access error."
            }, status=STATUS.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)
    
    @action(detail=True, methods=["POST"], url_path="directors")
    def update_or_create_directors(self, request: Request, *args, **kwargs):
        user: User = request.user
        if not user.is_staff:
            return Response({"error": "Access error."}, status=STATUS.HTTP_403_FORBIDDEN)

        company = self.get_object()
        directors = request.data.get("directors", [])
        secretary = request.data.get("secretary")

        secretary_serializer = None
        if secretary:
            existing = CompanySecretary.objects.filter(company=company).first()
            secretary_serializer = CompanySecretaryNoCompanyWriteSerializer(
                instance=existing,
                data=secretary,
                partial=existing is not None,
                context={"company": company},
            )
            error = validate_serializer(serializer=secretary_serializer)
            if error:
                return error

        prepared = []
        for raw in directors:
            d = dict(raw)  
            position = d.pop("position", None)
            director_id = d.pop("director_id", None)
            has_date = "date_of_appointment" in d
            date_of_appointment = d.pop("date_of_appointment", None) or None  # "" -> None

            if not position:
                logger.error(f"Missing position for director: {d}")
                return Response(
                    {"error": "Position is required for each director."},
                    status=STATUS.HTTP_400_BAD_REQUEST,
                )

            individual_id = d.get("id")
            national_id = (
                Individuals.normalize_national_id(d["national_id"])
                if d.get("national_id") else None
            )

            director_serializer = IndividualDirectorSerializer(data=d)
            error = validate_serializer(serializer=director_serializer)
            if error:
                logger.error(f"Validation error for director: {d}, Error: {error.data}")
                return error

            i_data = dict(director_serializer.validated_data)
            i_data.pop("id", None)

            prepared.append({
                "individual_id": individual_id,
                "national_id": national_id,
                "i_data": i_data,
                "position": position,
                "director_id": director_id,
                "has_date": has_date,
                "date_of_appointment": date_of_appointment,
            })

        with transaction.atomic():
            for item in prepared:
                individual = None
                if item["individual_id"]:
                    individual = Individuals.objects.filter(pk=item["individual_id"]).first()
                if individual is None and item["national_id"]:
                    individual = Individuals.objects.filter(national_id=item["national_id"]).first()

                if individual is None:
                    individual = Individuals.objects.create(**item["i_data"])
                else:
                    for attr, value in item["i_data"].items():
                        setattr(individual, attr, value)
                    individual.save()

                defaults = {}
                if item["has_date"]:
                    defaults["date_of_appointment"] = item["date_of_appointment"]

                link = None
                if item["director_id"]:
                    link = CompanyDirector.objects.filter(
                        pk=item["director_id"], company=company
                    ).first()

                if link:
                    clash = (
                        CompanyDirector.objects
                        .filter(company=company, individual=individual, position=item["position"])
                        .exclude(pk=link.pk)
                        .exists()
                    )
                    if clash:
                        transaction.set_rollback(True)
                        return Response(
                            {"error": f"{individual.full_name} already holds the position "
                                    f"'{item['position']}' in this company."},
                            status=STATUS.HTTP_400_BAD_REQUEST,
                        )
                    link.individual = individual
                    link.position = item["position"]
                    for k, v in defaults.items():
                        setattr(link, k, v)
                    link.save()
                else:
                    CompanyDirector.objects.update_or_create(
                        company=company,
                        individual=individual,
                        position=item["position"],
                        defaults=defaults,
                    )

            if secretary_serializer:
                secretary_serializer.save(company=company)

        company.refresh_from_db()
        appointment = company.secretary_appointments.select_related("secretary").first()

        return Response(
            {
                **CompanyDirectorsSerializer(instance=company).data,
                "company_company_secretary": (
                    CompanySecretaryNoCompanyReadSerializer(appointment).data
                    if appointment else None
                ),
            },
            status=STATUS.HTTP_200_OK,
        )
    
    @staticmethod
    def _upsert_management_individual(data):
        """Create or update the individual behind a management slot."""
        individual_data = dict(data)
        individual_id = individual_data.pop("id", None)
        national_id = individual_data.get("national_id")

        individual = None
        if individual_id:
            individual = Individuals.objects.filter(pk=individual_id).first()
        if individual is None and national_id:
            individual = Individuals.objects.filter(national_id=national_id).first()

        if individual is None:
            individual_data.setdefault("gender", "unknown")
            return Individuals.objects.create(**individual_data)

        for attr, value in individual_data.items():
            setattr(individual, attr, value)
        individual.save()
        return individual

    @action(detail=True, methods=["POST"], url_path="management")
    def update_or_create_management(self, request: Request, *args, **kwargs):
        user: User = request.user
        if not user.is_staff:
            return Response({"error": "Access error."}, status=STATUS.HTTP_403_FORBIDDEN)

        company = self.get_object()
        data = request.data or {}

        prepared = []
        for role, key in (
            (CompanyManagement.Role.EXECUTIVE_HEAD, "executive_head"),
            (CompanyManagement.Role.FINANCE_HEAD, "finance_head"),
        ):
            if key not in data:
                continue
            raw = data.get(key)
            if not raw:
                prepared.append({"role": role, "clear": True})
                continue
            serializer = CompanyManagementMemberWriteSerializer(
                data=raw, context={"role": role}
            )
            error = validate_serializer(serializer=serializer)
            if error:
                return error
            prepared.append({"role": role, "data": serializer.validated_data})

        others_supplied = "others" in data
        if others_supplied:
            for raw in data.get("others") or []:
                serializer = CompanyManagementMemberWriteSerializer(
                    data=raw, context={"role": CompanyManagement.Role.MANAGER}
                )
                error = validate_serializer(serializer=serializer)
                if error:
                    return error
                prepared.append(
                    {"role": CompanyManagement.Role.MANAGER, "data": serializer.validated_data}
                )

        members = [item["data"] for item in prepared if item.get("data")]
        national_ids = [m["individual"].get("national_id") for m in members]
        national_ids = [n for n in national_ids if n]
        individual_ids = [m["individual"].get("id") for m in members]
        individual_ids = [i for i in individual_ids if i]

        if len(national_ids) != len(set(national_ids)) or len(individual_ids) != len(set(individual_ids)):
            return Response(
                {"error": "The same individual cannot hold more than one management position."},
                status=STATUS.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            kept_manager_ids = []
            for item in prepared:
                role = item["role"]

                if item.get("clear"):
                    CompanyManagement.objects.filter(company=company, role=role).delete()
                    continue

                member = item["data"]
                individual = self._upsert_management_individual(member["individual"])

                # Reuse the row this member already owns so a form resubmitted without
                # ids updates that row instead of colliding with itself.
                link = None
                if member.get("id"):
                    link = CompanyManagement.objects.filter(
                        pk=member["id"], company=company, role=role
                    ).first()
                if link is None:
                    link = CompanyManagement.objects.filter(
                        company=company, individual=individual, role=role
                    ).first()
                if link is None and role != CompanyManagement.Role.MANAGER:
                    link = CompanyManagement.objects.filter(
                        company=company, role=role
                    ).first()

                clash = CompanyManagement.objects.filter(
                    company=company, individual=individual
                )
                if link:
                    clash = clash.exclude(pk=link.pk)
                clash = clash.first()
                if clash:
                    transaction.set_rollback(True)
                    return Response(
                        {
                            "error": f"{individual.full_name} already holds the "
                            f"'{clash.get_role_display()}' position in this company."
                        },
                        status=STATUS.HTTP_400_BAD_REQUEST,
                    )

                defaults = {
                    "individual": individual,
                    "title": member.get("title") or None,
                    "updated_by": user,
                }

                if link is None:
                    link = CompanyManagement.objects.create(
                        company=company, role=role, **defaults
                    )
                else:
                    for attr, value in defaults.items():
                        setattr(link, attr, value)
                    link.save()

                if role == CompanyManagement.Role.MANAGER:
                    kept_manager_ids.append(link.pk)

            if others_supplied:
                CompanyManagement.objects.filter(
                    company=company, role=CompanyManagement.Role.MANAGER
                ).exclude(pk__in=kept_manager_ids).delete()

        company.refresh_from_db()
        return Response(
            {"management": serialize_company_management(company)},
            status=STATUS.HTTP_200_OK,
        )

    @action(detail=True, methods=["POST"], url_path="shareholders")
    def update_or_create_shareholders(self, request:Request, *args, **kwargs):
        user:User = request.user
        if not user.is_staff:
            return Response({
                "error" : "Access error."
            }, status=STATUS.HTTP_403_FORBIDDEN)
        
        company = self.get_object()
        data = request.data.copy()
        shareholders = data.pop("shareholders", [])

        with transaction.atomic():
            shareholding = CompanyShareholding.objects.filter(pk=data.get("id")).first()
            if shareholding is None:
                shareholding = CompanyShareholding.objects.filter(company=company).first()

            if shareholding:
                shareholding_serializer = CompanyShareholdingWriteSerializer(
                    data=data,
                    instance=shareholding,
                    partial=True,
                    context={"request": request}
                )
                error = validate_serializer(serializer=shareholding_serializer)
                if error:
                    return error
                shareholding = self.perform_update(serializer=shareholding_serializer)
            else:
                data["company"] = company.id
                shareholding_serializer = CompanyShareholdingWriteSerializer(data=data)
                error = validate_serializer(serializer=shareholding_serializer)
                if error:
                    return error
                shareholding = self.perform_create(serializer=shareholding_serializer)  

            validated_shareholders = []
            for s in shareholders:
                shareholder_serializer = ShareholderWriteSerializer(data=s)
                error = validate_serializer(serializer=shareholder_serializer)
                if error:
                    return error
                validated_shareholders.append((s.get("id"), shareholder_serializer.validated_data))

            for shareholder_id, validated_data in validated_shareholders:
                validated_data['updated_by'] = user
                if shareholder_id:
                    Shareholder.objects.filter(
                        pk=shareholder_id,
                        shareholding=shareholding,
                    ).update(**validated_data)
                else:
                    Shareholder.objects.create(
                        shareholding=shareholding,
                        **validated_data,
                    )


        read_serializer = ShareholdingsSerializers(shareholding)
        return Response(read_serializer.data, status=STATUS.HTTP_200_OK)

class TokenFreeCompanyQueryViewSet(GenericViewSet):
    authentication_classes = [APIKeyAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_classes = [UserRateThrottle]

    queryset = Company.objects.select_related(
        "overview").filter(is_deleted=False)
    
    serializer_class = GeneralCompanyDetailsSerializer
    pagination_class = None

    def list(self, request, *args, **kwargs):
        search_value = request.query_params.get("search", "").strip()
        if not search_value:
            raise ValidationError({"search": "Search value is required."})

        matches = self.get_queryset().filter(
                  Q(registered_name__icontains=search_value)
                | Q(registration_number__iexact=search_value)
                | Q(re_registration_number__iexact=search_value)
            )[:5]

        if matches.count() == 0:
            raise Http404("No company found with that search value.")
        return Response(self.get_serializer(
            instance=matches, 
            many= True
        ).data)