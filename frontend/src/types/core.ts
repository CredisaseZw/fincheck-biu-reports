import type { InsolvencyRecordFormData } from "@/hooks/useInsolvencyRecordsDetails";
import type { PublicInformationFormData } from "@/hooks/usePublicInformation";
import type { FinancialEntryFormData } from "@/hooks/useFinancialsDetails";
import type { LucideIcon } from "lucide-react";
import type { ComponentType } from "react";
import type { ProfessionalsFormData } from "@/hooks/useProfessionalPartners";
import type { RegistrationAccountsFormData } from "@/hooks/useRegistrationAccounts";
import type { TradeReferenceFormData } from "@/hooks/useTradeRefences";
import type { BankerAccountFormData } from "@/hooks/useBankersDetails";
import type { CompanyStructureFormData } from "@/hooks/useCompanyStructure";
import type { CompanyOperationsFormData } from "@/hooks/useCompanyOperations";
import type { ShareholdingsFormData } from "@/hooks/useShareholdingDetails";
import type { DirectorFormData } from "@/hooks/useDirectors"
import type { ReportDetailsFormData } from "@/hooks/useReportDetails";
import type { CompanyOverviewFormData } from "@/hooks/useCompanyOverview";
import type { ReportExtrasFormData } from "@/hooks/useReportExtras";
import { INDUSTRIES } from "@/constants";
export interface RouteItem  {
    name: string;
    link?: string;
    icon?: LucideIcon;
    component?: ComponentType<any>;
    children?: RouteItem[]
};

export interface Header {
  name: string,
  value?: string,
  className?: string,
  colSpan?: number
  textAlign?: "center" | "left" | "end"
}

export interface PaginationData {
  count :number,
  prev?: string,
  next?: string
}

export interface DRFResponse<T> extends PaginationData{
  results: T[];
}

interface Timestamps {
  created_at: string;
  updated_at: string;
}
export interface ListCompany extends Timestamps {
  id: number;
  company_name: string;
  registered_name: string;
  re_registration_number : string | null;
  trading_name: string | null;
  registration_number: string | null;
  refer_type: string;
  email: string | null;
  telephone_number: string | null;
  is_active: boolean;
  is_company_verified: boolean;
}

export interface ListIndividual extends Timestamps {
  id: number;
  full_name: string;
  national_id: string;
  gender: string | null;
  marital_status: string | null;
  mobile_number: string | null;
  email: string | null;
  nationality: string | null;
  refer_type: string;
}
export interface MiniCompany {
  id: number;
  type: "company";
  registered_name: string;
  re_registration_number:  string | null
  trading_name: string | null;
  address_registered: string;
  registration_number : string | null;
  email: string | null;
}

export interface MiniIndividual {
  id: number;
  type: "individual";
  full_name: string;
  national_id: string;
  residential_address: string;
  mobile_number: string;
  email: string | null;
}
interface Extras {
  debtor_object_id : number,
  debtor_type : EntityValue      
}
export interface MiniDebtor  {
  extras : Extras,
  name :string
}
export interface onSelectEntityProps {
  id: number
  value: string | null, 
  uniqueID: string|null|undefined,
  email?: string | null
}
export interface ListReport extends Timestamps{
  id: number;
  enquiry_reference: string;
  report_narration: string | null
  analyst_name :  string | null
  client: MiniCompany | MiniIndividual;
  subject: MiniCompany | MiniIndividual;
  subject_type : EntityValue,
  client_type :EntityValue
  suspension_reason : string | null,
  is_stale : boolean
  status : "draft" | "finalized" | "in_progress" | "suspended"
  overall_risk_rating : number | null,
  username : string | null,
  username_mobile: string | null,
  contact_person: string | null,
  report_pdf : string | null,
  report_date:string |null,
  finalized_at : string | null
}
export interface APIKeyContent {
  prefix: string,
  raw: string | null,
  name: string | null,
  expires_at: string | null,
  created_at: string,
  revoked_at: string | null
  is_active: boolean
}
export interface User {
  id: number;
  full_name: string;
  email: string;
  client: MiniCompany | MiniIndividual | null;
  i_a: boolean | string;
  i_s: boolean | string,
  api_keys: APIKeyContent | null
}

export interface SignInResponse extends User {
  tokens : {
      access: string,
      refresh: string
  }
}
export type Currencies = "USD" | "ZiG" | "AUD" | "CAD" | "CHF" | "ZAR" 
export type EntityValue = "company" | "individual"
export type EntityMode = "client" | "subject"
type CreditRecordStatus = "open" | "settled" | "disputed" | "written_off"
export interface CompanyOverview {
  id: number;
  trading_status: "active" | "inactive" | "administration" | "insolvent"
  legal_form: "pvt_ltd" 
  | "plc" 
  | "pbc" 
  | "partnership" 
  | "trust" 
  | "joint_venture" 
  | "cooperative" 
  | "sole_trader";
  number_of_employees: number;
  }

export interface CompanyStructure {
  holding_company: string;
  subsidiaries: string;
  associated_companies: string;
  divisions: string;
  branches: string;
}

export type ManagementRole = "executive_head" | "finance_head" | "manager";

export interface ManagementMember {
  id: number;
  role: ManagementRole;
  title: string | null;
  individual: number;
  national_id: string | null;
  full_name: string;
  email: string | null;
  gender: "male" | "female" | "unknown" | null;
  date_of_birth: string | null;
  mobile_number: string | null;
  residential_address: string | null;
  address_prev: string | null;
  directorships: string[];
  insolvencies_judgements: string | null;
}

export interface CompanyManagement {
  executive_head: ManagementMember | null;
  finance_head: ManagementMember | null;
  others: ManagementMember[];
}

export interface CompanyOperations {
  id: number;
  industry: string;
  target_markets: string;
  operations_territories: string;
  property_ownership: string;
  operational_areas: string;
  import_export: string;
  purchase_supplier_scope : "local" | "local_and_international" | "international";
  sales_payment_terms: "cash_only" | "cash_and_credit" | "credit_only";
  purchases_payment_terms: "cash_only" | "cash_and_credit" | "credit_only";
}
type DirectorPositions = "director" | "secretary" | "other";
export interface MiniCompanyDirector {
  id: number,
  position: DirectorPositions,
  company: MiniCompany,
  company_credit_records: string | null,
}
export interface  CompanyDirector extends Timestamps {
  position: DirectorPositions
  id: number,
  individual:number,
  date_of_appointment: string | null;
  individual_detail? : Individual | null
  other_individual_directorships: string[] | null
}

export interface Shareholding extends Timestamps {
  id: number;
  issued_share_capital : string | null;
  numbers_of_shareholders: number;
  authorized_capital: string | null;
  shareholders: Shareholder[];
}

export interface Shareholder {
  id: number;
  full_name: string;
  address: string;
  number_of_shares: number | null;
  percentage_ownership: string | null;
  is_pep : boolean
}

export interface RegistrationAccount {
  id: number;
  tin_number: string | null;
  vat_number: string | null;
  nssa_number: string | null;
  praz_number: string | null;
  tax_clearance_expiration_date: string | null;
  is_tax_clearance_expiration_date : boolean
  is_tin_verified: boolean;
  is_vat_verified: boolean;
  is_nssa_verified: boolean;
  is_praz_verified: boolean;
}

export interface BankerAccount {
  id: number;
  bank?: string;
  branch?: string;
  prev_reports?: { key: number | string | null; date: string; text: string }[];
  account_name?: string;
  account_type?: "current" | "savings" | "loan" | "fixed_deposit" | "none" | null;
  account_number?: string;
  date_of_acquirement?: string;
  bank_code_narration?: "A" | "B" | "C" | "D" | "E" | "none";
  currency?: string | null;
  amount?: string | null;
  period?: string | null;
}

export interface ProfessionalPartner {
  id: number;
  auditors: string;
  lawyers: string;
}
export interface FinancialFile{
  id: number,
  file : string | null;
  file_title : string | null
}
export interface Financial {
  id: number;
  total_assets: string | null;
  net_profit: string | null;
  net_worth: string | null;
  asset_ratio : string | null;
  total_revenue: string | null;
  financial_year: number;
  files: FinancialFile[]
}

// Subject (Individual)
export interface EmploymentInformation {
  id: number;
  employer: string | null;
  position: string | null;
  employer_industry: (typeof INDUSTRIES)["options"][number];
  employer_industry_type: string | null
  employment_address: string | null
  employment_status: "employed" | "self_employed" | "unemployed" | "part_time" | "retired" | "student";
  years_employed: number | null;
  monthly_income: string | null;
  previous_employer: string | null;
}

export interface NextOfKin {
  id: number;
  name?: string;
  relationship?: string;
  contact_number?: string;
}
export interface Claim {
  id: number;
  creditor_name: string;
  currency: Currencies;
  amount: string;
  claim_date: string;
  status: CreditRecordStatus;
  debtor : MiniDebtor
  account_number : string | null,
  overdue_balance : string | null
}

export interface Absconder {
  id: number;
  creditor_name: string;
  currency: Currencies;
  amount: string;
  start_date: string;
  status: CreditRecordStatus;
  debtor : MiniDebtor
  account_number : string | null,
  overdue_balance : string | null
}

export interface CourtJudgement {
  id: number;
  court_name: string;
  case_number: string;
  currency: Currencies;
  judgement_date: string;
  amount: string;
  status: CreditRecordStatus;
  plaintf_name:  string | null
}

export interface InsolvencyRecord {
  id: number;
  start_date : string,
  end_date:string,
  court_reference: string;
  insolvency_type: "insolvent" | "judicial_management";
}

export interface PublicInformation {
  id: number;
  summary: string;
  record_date: string
  link: string | null;
}

export interface TradeReference {
  id: number;
  referenced_date: string;
  name: string;
  contact_info: string | null;
  reference_source: string | null;
  position: string | null;
  credit_limit: string | null;
  credit_terms: string | null;
  payment_trend: "good" | "fair" | "poor" | null;
}

export interface CommonFields extends Timestamps{
  id: number;
  email: string | null;
  claims: Claim[];
  absconders: Absconder[];
  court_judgements: CourtJudgement[];
  insolvency_records: InsolvencyRecord[];
  public_information: PublicInformation[];
  banker_accounts: BankerAccount[];
  trade_references : TradeReference[];
  registration_accounts: RegistrationAccount;
  professional_partners: ProfessionalPartner;
  financials: Financial;
}
export type CompanySecretary = {
  id: number;
  secretary: MiniCompany |  null;
  date_of_appointment: string | null;
} | null;
export interface Company extends CommonFields{
  company_name: string;
  re_registration_number: string | null;
  company_company_secretary: CompanySecretary;
  registration_number: string| null;
  registered_name: string;
  date_of_incorporation: string | null;
  date_of_registration: string;
  trading_name: string | null;
  refer_type: string;
  address_registered: string;
  address_operations: string;
  telephone_number: string | null;
  mobile_number: string | null;
  website: string | null;
  is_address_registered_verified: boolean;
  is_verified: boolean;
  is_active: boolean;
  is_deleted: boolean;
  overview: CompanyOverview | null;
  structure: CompanyStructure | null;
  operations: CompanyOperations | null;
  management: CompanyManagement | null;
  directors: CompanyDirector[];
  shareholdings: Shareholding | null;
}

export interface Individual extends CommonFields {
  full_name: string;
  national_id: string;
  date_of_birth: string;
  gender: "male" | "female" | "unknown";
  marital_status: "single" | "married" | "divorced" | "widowed";
  external_directors: string | null;
  nationality: string | null;
  residential_address: string | null;
  mobile_number: string;
  whatsapp_number: string | null;
  status: string | null;
  refer_type: string;
  is_pep: boolean,
  is_address_registered: boolean;
  insolvencies_judgements: string | null;
  employment_information: EmploymentInformation | null;
  next_of_kin: NextOfKin | null;
  address_prev:  string | null;
  directorships: MiniCompanyDirector[]
}

export interface Report extends Timestamps {
  id: number;
  enquiry_reference: string;
  client: Company | Individual;
  subject: Individual | Company;
  client_type : EntityValue;
  subject_type: EntityValue
  overall_risk_rating : string | null,
  summary : string | null
  username: string | null
  username_mobile : string | null,
  report_narration: string | null
  analyst_name :  string | null
  contact_person:string | null
  contact_person_mobile: string | null
  last_report :string | null
  suspension_reason : string | null,
  is_stale : boolean
  report_date : string | null
  status : "draft" | "finalized"
  report_reason:  'credit_line' | 'kyc' |  'kys' | 'rentals' | 'loan' | 'insurance_assets' | 'insurance_loan' | 'insurance_supplier_cover' | 'other'
  currency: Currencies | null
  amount: string | null
  period: string | null
  occurrence: "once_off" | "recurring" | null  
}
export interface Address {
  street_address: string ;
  line_2?: string | undefined;
  country: string;
  province: string;
  city: string;
  postal_code?: string | undefined;
};

export interface DefaultHeaderProps{
  client_default_search : string,
  client_unique_id: string,
  subject_default_search : string,
  subject_unique_id:string,
  enquiry_reference : string,
  last_report: string | null,
  report_date: string | null,
  created_at : string,

}

export interface MonthlySummary {
  year: number,
  label: string,
  count: number,
  month: number
}

interface StatsPeriod {
  active: number;
  finalized: number;
}

export interface ReportStats {
  today: StatsPeriod;
  this_month: StatsPeriod;
  this_year: StatsPeriod;
}
interface ReportEntityProps {
  subject_object_id?: number | null
  subject_type?: EntityValue | null
  report_id : number | undefined
}
export interface EntityInformationProps{
  entity_type : EntityValue,
  id: number
} 

export type ISODateTime = string;
export type ISODate = string;
export type ReportMode = "month" | "period_month";
export type ReportGroupBy = "client" | "subject"

export interface ReportPeriod {
  label: string;
  start: ISODate;
  end: ISODate;
}

export interface ReportItem {
  id: number;
  enquiry_reference: string;
  name: string;
  report_date: ISODateTime;
}

export interface ReportGroup {
  entity_id: number;
  name: string;
  count: number;
  reports: ReportItem[];
}

export interface BizsafeReportSummaryResponse {
  mode: ReportMode;
  group_by: ReportGroupBy;
  period: ReportPeriod;
  results: ReportGroup[];
}
export interface AbsconderProps extends ReportEntityProps{
  absconders_data: Absconder[]
}
export interface ClaimsProps extends ReportEntityProps{
  claims_data: Claim[]
}
export interface CourtJudgementsProps extends ReportEntityProps{
  court_judgements_data: CourtJudgement[]
}
export interface InsolvencyRecordsProps extends ReportEntityProps{
  insolvency_data : InsolvencyRecordFormData[]
}
export interface PublicInformationProps extends ReportEntityProps{
  public_information_data: PublicInformationFormData[]
}
export interface FinancialsProps extends ReportEntityProps{
  financials_data?: FinancialEntryFormData
}
export interface ProfessionalsProps extends ReportEntityProps{
  professionals_data: ProfessionalsFormData | undefined
}
export interface RegistrationsAccountsProps extends ReportEntityProps{
  accounts_data : RegistrationAccountsFormData | undefined
}
export interface TradeReferencesProps extends ReportEntityProps{
  trade_references_data: TradeReferenceFormData[] 
}
export interface BankerDetailsProps extends ReportEntityProps{
  banker_accounts : BankerAccountFormData[]
}
export interface CompanyStructureProps extends ReportEntityProps{
  structure_data : CompanyStructureFormData | undefined
}
export interface CompanyOperationsProps extends ReportEntityProps{
  operations_data : CompanyOperationsFormData | undefined
}
export interface CompanyManagementProps extends ReportEntityProps{
  management_data : CompanyManagement | undefined
}
export interface ManagementMemberCardProps {
  heading: string
  base: string
  role: ManagementRole
  subject_object_id?: number | null
  register: any
  control: any
  errors: any
  watch: any
  setValue: any
  onRemove?: () => void
}
export interface CompanyShareholdingProps extends ReportEntityProps{
  shareholdings_data : ShareholdingsFormData | undefined
}

export type CompanyDirectorData = {
directors_data: {
    directors: DirectorFormData[]
    company_company_secretary?: {
      company: number | undefined;
      secretary: number |  undefined;
      secretary_name: string | undefined
      date_of_appointment: string | undefined;
    }
  } | undefined
} 
export interface CompanyDirectorsProps extends ReportEntityProps, CompanyDirectorData {}

export interface ReportDetailsProps extends ReportEntityProps{
  report_data : ReportDetailsFormData | undefined
}

export interface CompanyOverviewProps extends ReportEntityProps{
  company_overview : CompanyOverviewFormData | undefined
}

export interface ReportExtrasProps extends ReportEntityProps{
  report_extras: ReportExtrasFormData| undefined
}
export interface IndividualDirectorsFormData {
  other_directors: MiniCompanyDirector[],
  external_directors: string | null
} 
export interface IndividualDirectorsProps extends ReportEntityProps{
  directorships_data: IndividualDirectorsFormData | undefined
}