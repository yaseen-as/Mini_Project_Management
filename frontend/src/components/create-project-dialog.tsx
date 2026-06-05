"use client";

import { useState } from "react";
import { useForm, Controller } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Badge } from "@/components/ui/badge";
import { apiErrorMessage } from "@/lib/api";
import { useCreateProject, useUsers } from "@/lib/queries";

const schema = z.object({
  name: z.string().min(1).max(200),
  description: z.string().max(5000).optional(),
  member_ids: z.array(z.number()).default([]),
});
type FormValues = z.infer<typeof schema>;

export function CreateProjectDialog() {
  const [open, setOpen] = useState(false);
  const create = useCreateProject();
  const users = useUsers(1, 100);
  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { member_ids: [] },
  });

  async function onSubmit(values: FormValues) {
    try {
      await create.mutateAsync({
        name: values.name,
        description: values.description || undefined,
        member_ids: values.member_ids,
      });
      toast.success("Project created");
      form.reset({ member_ids: [] });
      setOpen(false);
    } catch (e) {
      toast.error(apiErrorMessage(e, "Could not create project"));
    }
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button>New project</Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Create project</DialogTitle>
          <DialogDescription>
            Group related tasks and pick who can access this project.
          </DialogDescription>
        </DialogHeader>
        <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
          <div className="space-y-1.5">
            <Label htmlFor="name">Name</Label>
            <Input id="name" {...form.register("name")} />
            {form.formState.errors.name && (
              <p className="text-xs text-destructive">{form.formState.errors.name.message}</p>
            )}
          </div>
          <div className="space-y-1.5">
            <Label htmlFor="description">Description</Label>
            <Textarea id="description" {...form.register("description")} />
          </div>
          <div className="space-y-1.5">
            <Label>Members</Label>
            <p className="text-xs text-muted-foreground">
              Only selected members (and admins) can access this project.
            </p>
            <Controller
              control={form.control}
              name="member_ids"
              render={({ field }) => (
                <div className="max-h-44 space-y-1 overflow-y-auto rounded-md border p-2">
                  {users.isLoading && (
                    <p className="px-1 py-2 text-sm text-muted-foreground">Loading users…</p>
                  )}
                  {users.data?.items.map((u) => {
                    const checked = field.value?.includes(u.id) ?? false;
                    return (
                      <label
                        key={u.id}
                        className="flex cursor-pointer items-center gap-2 rounded px-1 py-1 text-sm hover:bg-accent"
                      >
                        <input
                          type="checkbox"
                          className="h-4 w-4"
                          checked={checked}
                          onChange={(e) => {
                            const next = new Set(field.value ?? []);
                            if (e.target.checked) next.add(u.id);
                            else next.delete(u.id);
                            field.onChange([...next]);
                          }}
                        />
                        <span className="flex-1 truncate">
                          {u.name}{" "}
                          <span className="text-muted-foreground">({u.email})</span>
                        </span>
                        {u.role === "admin" && (
                          <Badge variant="secondary" className="text-[10px]">
                            admin
                          </Badge>
                        )}
                      </label>
                    );
                  })}
                </div>
              )}
            />
          </div>
          <DialogFooter>
            <Button type="submit" disabled={form.formState.isSubmitting}>
              {form.formState.isSubmitting ? "Creating..." : "Create"}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
