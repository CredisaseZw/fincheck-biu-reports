import CustomDialogClose from "@/components/general/CustomDialogClose";
import CustomDialogueHeader from "@/components/general/CustomDialogueHeader"
import OptionButton from "@/components/general/OptionButton"
import { Dialog, DialogContent, DialogTrigger } from "@/components/ui/dialog"
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import useActivateAPIKey from "@/hooks/useActivateAPIKey"
import type { APIKeyContent } from "@/types/core"
import { AlertCircle, KeyIcon } from "lucide-react"

interface props{
    user_id: number,
    api_key: APIKeyContent | null
}
function ActivateAPIKeyDialogue({
    api_key,
    user_id
}: props) {
    const {
        open,
        isPending,
        apiState,
        setOpen,
        register,
        handleSubmit,
        onSubmit,
    } = useActivateAPIKey({ api_key, user_id })
    return (
    <Dialog
        open = {open}
        onOpenChange={setOpen}
    >
        <DialogTrigger>
            <OptionButton
                Icon={KeyIcon}
                label = {api_key ? "Edit API Keys"  :"Activate Api key"}
            />
        </DialogTrigger>
        <DialogContent className="md:max-w-129 overflow-hidden">
            <CustomDialogueHeader title={api_key ? "Edit API Keys"  :"Activate API Key"} />
            <form id="api-form" onSubmit={handleSubmit(onSubmit)} className="flex flex-col gap-4 min-w-0">
                <div className="form-group">
                    <Label>Name</Label>
                    <Input
                        { ...register("name") }
                    />
                </div>
                <div className="form-group">
                    <Label>Expires at</Label>
                    <Input 
                        type = {"datetime-local"}
                        {... register("expires_at")} />
                </div>
            </form>
            {
                api_key &&
                !apiState.isActive &&
                <div className="border border-red-600 flex flex-row gap-3 p-4 rounded-md bg-red-100/70 dark:bg-red-900/10">
                    <AlertCircle className="self-center text-red-600"/>
                    <div>
                        <h6 className="text-red-600">API Key is deactivated.</h6>
                        <span className="text-muted-foreground">Press regenerate to regenerate the key.</span>
                    </div>
                </div>
            }
           {
                api_key && apiState.isActive && (
                <div className="card w-full min-w-0">
                    <h6 className="font-bold">Available API Key</h6>
                    <code className="block break-all whitespace-normal text-muted-foreground italic text-sm">
                        {apiState.prefix ?? "Prefix unavailable."}
                    </code>
                </div>
            )}
            <CustomDialogClose
                form="api-form"
                btnLabel={api_key ? "Regenerate key" :"Activate Key"}
                loading = {isPending}
            />
        </DialogContent>
    </Dialog>

)
}

export default ActivateAPIKeyDialogue