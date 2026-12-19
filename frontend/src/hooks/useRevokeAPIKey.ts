import { useState } from "react";
import useInstanceMutation from "./api/useInstanceMutation";
import { useQueryClient } from "@tanstack/react-query";
import { handleAxiosError } from "@/lib/utils";

function useRevokeAPIKey() {
    const [open, setOpen] = useState(false);
    const {mutate, isPending } = useInstanceMutation();
    const client = useQueryClient()

    const onRevoke = (user_id: number) => {
        mutate({
            url:  `/api/users/${user_id}/revoke-api-key/`,
            mode: "deletion"
        }, {
            onSuccess : ()=> {
                client.invalidateQueries({
                    queryKey : ["users"]
                });
                setOpen(false)
            },
            onError: (error)=> handleAxiosError(error)
        }
        )
    }   
    return {
        open,
        isPending,
        setOpen,
        onRevoke
    }
}

export default useRevokeAPIKey