"use client";

import { useMemo, useState } from "react";
import { toast } from "sonner";

import { Badge } from "@/components/ui/badge";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { CreateTaskDialog } from "@/components/create-task-dialog";
import { useAuth } from "@/lib/auth";
import { apiErrorMessage } from "@/lib/api";
import { useProjects, useTasks, useUpdateTaskStatus, useUsers } from "@/lib/queries";
import type { TaskStatus } from "@/types/api";

const ALL = "all";

const statusLabel: Record<TaskStatus, string> = {
  todo: "To do",
  in_progress: "In progress",
  done: "Done",
};

const statusVariant: Record<TaskStatus, "muted" | "warning" | "success"> = {
  todo: "muted",
  in_progress: "warning",
  done: "success",
};

export default function TasksPage() {
  const { user } = useAuth();
  const [projectId, setProjectId] = useState<string>(ALL);
  const [status, setStatus] = useState<string>(ALL);
  const [assignee, setAssignee] = useState<string>(ALL);

  const filters = useMemo(
    () => ({
      project_id: projectId !== ALL ? Number(projectId) : undefined,
      status: status !== ALL ? (status as TaskStatus) : undefined,
      assigned_to: assignee !== ALL ? Number(assignee) : undefined,
    }),
    [projectId, status, assignee]
  );

  const projects = useProjects({ size: 200 });
  const users = useUsers(1, 200);
  const tasks = useTasks(filters);
  const updateStatus = useUpdateTaskStatus();

  const projectName = (id: number) =>
    projects.data?.items.find((p) => p.id === id)?.name ?? `#${id}`;
  const userName = (id: number | null) =>
    id == null ? "—" : users.data?.items.find((u) => u.id === id)?.name ?? `#${id}`;

  async function onChangeStatus(taskId: number, newStatus: TaskStatus) {
    try {
      await updateStatus.mutateAsync({ id: taskId, status: newStatus });
      toast.success("Status updated");
    } catch (e) {
      toast.error(apiErrorMessage(e, "Could not update status"));
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold">Tasks</h1>
          <p className="text-sm text-muted-foreground">Work items across all projects.</p>
        </div>
        {user?.role === "admin" && <CreateTaskDialog />}
      </div>

      <div className="flex flex-wrap gap-3">
        <div className="w-48">
          <Select value={projectId} onValueChange={setProjectId}>
            <SelectTrigger>
              <SelectValue placeholder="Project" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={ALL}>All projects</SelectItem>
              {projects.data?.items.map((p) => (
                <SelectItem key={p.id} value={String(p.id)}>
                  {p.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
        <div className="w-44">
          <Select value={status} onValueChange={setStatus}>
            <SelectTrigger>
              <SelectValue placeholder="Status" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={ALL}>All statuses</SelectItem>
              <SelectItem value="todo">To do</SelectItem>
              <SelectItem value="in_progress">In progress</SelectItem>
              <SelectItem value="done">Done</SelectItem>
            </SelectContent>
          </Select>
        </div>
        <div className="w-56">
          <Select value={assignee} onValueChange={setAssignee}>
            <SelectTrigger>
              <SelectValue placeholder="Assignee" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={ALL}>Anyone</SelectItem>
              {users.data?.items.map((u) => (
                <SelectItem key={u.id} value={String(u.id)}>
                  {u.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      </div>

      <div className="rounded-lg border">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead className="w-16">#</TableHead>
              <TableHead>Title</TableHead>
              <TableHead>Project</TableHead>
              <TableHead>Assignee</TableHead>
              <TableHead>Due</TableHead>
              <TableHead className="w-44">Status</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {tasks.isLoading && (
              <TableRow>
                <TableCell colSpan={6} className="text-center text-muted-foreground py-8">
                  Loading…
                </TableCell>
              </TableRow>
            )}
            {!tasks.isLoading && tasks.data?.items.length === 0 && (
              <TableRow>
                <TableCell colSpan={6} className="text-center text-muted-foreground py-8">
                  No tasks match these filters.
                </TableCell>
              </TableRow>
            )}
            {tasks.data?.items.map((t) => {
              const canEdit = user?.role === "admin" || t.assigned_to === user?.id;
              return (
                <TableRow key={t.id}>
                  <TableCell className="text-muted-foreground">{t.id}</TableCell>
                  <TableCell className="font-medium">{t.title}</TableCell>
                  <TableCell className="text-muted-foreground">
                    {projectName(t.project_id)}
                  </TableCell>
                  <TableCell className="text-muted-foreground">{userName(t.assigned_to)}</TableCell>
                  <TableCell className="text-muted-foreground">
                    {t.due_date ? new Date(t.due_date).toLocaleDateString() : "—"}
                  </TableCell>
                  <TableCell>
                    {canEdit ? (
                      <Select
                        value={t.status}
                        onValueChange={(v) => onChangeStatus(t.id, v as TaskStatus)}
                      >
                        <SelectTrigger className="h-8">
                          <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="todo">To do</SelectItem>
                          <SelectItem value="in_progress">In progress</SelectItem>
                          <SelectItem value="done">Done</SelectItem>
                        </SelectContent>
                      </Select>
                    ) : (
                      <Badge variant={statusVariant[t.status]}>{statusLabel[t.status]}</Badge>
                    )}
                  </TableCell>
                </TableRow>
              );
            })}
          </TableBody>
        </Table>
      </div>
    </div>
  );
}
