import { Button } from "../ui/button";
import { DialogClose, DialogFooter } from "../ui/dialog";
import * as React from "react"
import LoadingIndicator from "./LoadingIndicator";
import { Send } from "lucide-react";

type ButtonProps = React.ComponentPropsWithoutRef<"button"> &{
    loading?: boolean,
    children?: React.ReactNode,
    btnLabel?: string
}
export default function CustomDialogClose({
    loading = false,
    btnLabel = "Submit",
    children,
    ...rest}:ButtonProps) {
  return (
    <DialogFooter>
        <DialogClose>
            <Button variant={"ghost"}>Cancel</Button>
        </DialogClose>
        {children}
        <Button
            disabled = {loading}
            {...rest}
        >
            {
                loading
                ? <LoadingIndicator variant="button"/>
                : <Send/>
            }
            {
                loading
                ? "loading ..."
                : btnLabel
            }
        </Button>
    </DialogFooter>
  )
}
