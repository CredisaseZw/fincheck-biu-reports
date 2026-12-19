import type { APIKeyContent } from "@/types/core"
import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react"
import { useForm } from "react-hook-form";
import { z } from "zod";
import useInstanceMutation from "./api/useInstanceMutation";
import { useQueryClient } from "@tanstack/react-query";
import { cleanPayload, handleAxiosError, handleTrackChangedFields, toDatetimeLocal } from "@/lib/utils";
import { toast } from "sonner";

interface props{
    user_id: number,
    api_key: APIKeyContent | null
}

const schema = z.object({
    name: z.string().optional(),
    expires_at: z.string().optional(), 

})
export type ActivateAPIKeyData = z.infer<typeof schema>;
function useActivateAPIKey({ api_key, user_id }:props) {
    const [open, setOpen] = useState(false)
    const {mutate, isPending} = useInstanceMutation();
    const client = useQueryClient()
    const [apiState, setApiState] = useState({
        isActive : api_key?.is_active,
        prefix : api_key?.raw ?? api_key?.prefix ?? null
    })

    const {
        reset,
        register,
        handleSubmit
    } = useForm<ActivateAPIKeyData>({
        resolver :zodResolver(schema),
        defaultValues : {
            name : api_key?.name ?? undefined,
            expires_at: api_key?.expires_at ? toDatetimeLocal(api_key.expires_at) : undefined      }
    })

    const onSubmit = (data: ActivateAPIKeyData) => {
        if(!user_id){
            toast.error("User id required.")
            return;
        }
        let changes = handleTrackChangedFields({
            name: api_key?.name,
            expires_at: api_key?.expires_at
        }, data)
        changes = cleanPayload(changes)

        mutate({
            url : !api_key 
                ? `/api/users/${user_id}/enable-api-key/`
                : `/api/users/${user_id}/regenerate-api-key/`,
            mode : "create",
            data: changes
        },
        {
            onSuccess : (item: APIKeyContent)=>{
                setApiState(()=>({ prefix : item.raw, isActive: item.is_active }))
                reset({ name : item.name ?? undefined, expires_at: item.expires_at ? toDatetimeLocal(item.expires_at) : undefined  })
                client.invalidateQueries({ queryKey : ['users'] })
            },
            onError:(error)=>handleAxiosError(error)
        }
    )
    }
    return {
        open,
        isPending,
        apiState,
        setOpen,
        register,
        handleSubmit,
        onSubmit
    }
}

export default useActivateAPIKey