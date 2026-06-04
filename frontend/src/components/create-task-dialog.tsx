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
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { apiErrorMessage } from "@/lib/api";
import { useCreateTask, useProjects, useUsers } from "@/lib/queries";
import type { TaskStatus } from "@/types/api";

const schema = z.object({
  title: z.string().min(1).max(200),
  description: z.string().max(5000).optional(),
  project_id: z.coerce.number().int().positive(),
  assigned_to: z.string().optional(),
  due_date: z.string().optional(),
  status: z.enum(["todo", "in_progress", "done"]),
});
type FormValues = z.infer<typeof schema>;

export function CreateTaskDialog() {
  const [open, setOpen] = useState(false);
  const create = useCreateTask();
  const projects = useProjects({ size: 100 });
  const users = useUsers(1, 100);

  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { status: "todo", assigned_to: "unassigned" },
  });

  async function onSubmit(values: FormValues) {
    try {
      await create.mutateAsync({
        title: values.title,
        description: values.description || undefined,
        project_id: Number(values.project_id),
        assigned_to:
          values.assigned_to && values.assigned_to !== "unassigned"
            ? Number(values.assigned_to)
            : null,
        due_date: values.due_date || null,
        status: values.status as TaskStatus,
      });
      toast.success("Task created");
      form.reset({ status: "todo", assigned_to: "unassigned" });
      setOpen(false);
    } catch (e) {
      toast.error(apiErrorMessage(e, "Could not create task"));
    }
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button>New task</Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Create task</DialogTitle>
          <DialogDescription>Assign work to a teammate.</DialogDescription>
        </DialogHeader>
        <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
          <div className="space-y-1.5">
            <Label htmlFor="title">Title</Label>
            <Input id="title" {...form.register("title")} />
            {form.formState.errors.title && (
              <p className="text-xs text-destructive">{form.formState.errors.title.message}</p>
            )}
          </div>
          <div className="space-y-1.5">
            <Label htmlFor="description">Description</Label>
            <Textarea id="description" {...form.register("description")} />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-1.5">
              <Label>Project</Label>
              <Controller
                control={form.control}
                name="project_id"
                render={({ field }) => (
                  <Select
                    onValueChange={(v) => field.onChange(Number(v))}
                    value={field.value ? String(field.value) : undefined}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="Select project" />
                    </SelectTrigger>
                    <SelectContent>
                      {projects.data?.items.map((p) => (
                        <SelectItem key={p.id} value={String(p.id)}>
                          {p.name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                )}
              />
              {form.formState.errors.project_id && (
                <p className="text-xs text-destructive">Select a project</p>
              )}
            </div>

            <div className="space-y-1.5">
              <Label>Assignee</Label>
              <Controller
                control={form.control}
                name="assigned_to"
                render={({ field }) => (
                  <Select onValueChange={field.onChange} value={field.value}>
                    <SelectTrigger>
                      <SelectValue placeholder="Unassigned" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="unassigned">Unassigned</SelectItem>
                      {users.data?.items.map((u) => (
                        <SelectItem key={u.id} value={String(u.id)}>
                          {u.name} ({u.email})
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                )}
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-1.5">
              <Label htmlFor="due_date">Due date</Label>
              <Input id="due_date" type="date" {...form.register("due_date")} />
            </div>
            <div className="space-y-1.5">
              <Label>Status</Label>
              <Controller
                control={form.control}
                name="status"
                render={({ field }) => (
                  <Select onValueChange={field.onChange} value={field.value}>
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="todo">To do</SelectItem>
                      <SelectItem value="in_progress">In progress</SelectItem>
                      <SelectItem value="done">Done</SelectItem>
                    </SelectContent>
                  </Select>
                )}
              />
            </div>
          </div>

          <DialogFooter>
            <Button type="submit" disabled={form.formState.isSubmitting}>
              {form.formState.isSubmitting ? "Creating..." : "Create task"}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
