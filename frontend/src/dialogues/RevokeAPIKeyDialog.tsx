import { OptionButton } from "@/components/general/OptionButton";
import { 
    AlertDialogTrigger, 
    AlertDialog, 
    AlertDialogContent, 
    AlertDialogHeader, 
    AlertDialogTitle, 
    AlertDialogFooter,
    AlertDialogDescription } from "@/components/ui/alert-dialog";
import { Button } from "@/components/ui/button";
import useRevokeAPIKey from "@/hooks/useRevokeAPIKey";
import { XCircle } from "lucide-react";

interface props {
    user_id: number
}
function RevokeAPIKeyDialog({ user_id }:props) {
    const {
        isPending,
        open, 
        setOpen,
        onRevoke
    } = useRevokeAPIKey()

    return (
       <AlertDialog open={open} onOpenChange={setOpen}>
        <AlertDialogTrigger>
            <OptionButton
                variant={"danger"}
                Icon={XCircle}
                label={`Reovoke API key`}
            />
        </AlertDialogTrigger>
        <AlertDialogContent className="rounded-md">
            <AlertDialogHeader>
            <AlertDialogTitle className="flex items-center gap-2 ">
                Are you sure you want to revoke key?
            </AlertDialogTitle>
            <AlertDialogDescription className="text-muted-foreground">
                This action cannot be undone. Any applications, scripts, or integrations currently using this key will immediately lose access and stop working.
            </AlertDialogDescription>
            </AlertDialogHeader>

        <AlertDialogFooter>
            <Button variant={"ghost"} onClick={()=>setOpen(false)}>
                Cancel
            </Button>

            <Button
                disabled={isPending}
                onClick={()=> onRevoke(user_id)}
                className="bg-red-600 hover:bg-red-700 focus:ring-red-500 text-white"
            >
                {isPending ? "Loading ..." : `Revoke key`}
            </Button>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  )
}

export default RevokeAPIKeyDialog