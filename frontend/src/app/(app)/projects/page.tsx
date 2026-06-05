"use client";

import { useState } from "react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { CreateProjectDialog } from "@/components/create-project-dialog";
import { useAuth } from "@/lib/auth";
import { apiErrorMessage } from "@/lib/api";
import { useDeleteProject, useProjects } from "@/lib/queries";

export default function ProjectsPage() {
  const { user } = useAuth();
  const [q, setQ] = useState("");
  const { data, isLoading } = useProjects({ q });
  const del = useDeleteProject();

  async function handleDelete(id: number) {
    if (!confirm("Delete this project? All its tasks will be removed.")) return;
    try {
      await del.mutateAsync(id);
      toast.success("Project deleted");
    } catch (e) {
      toast.error(apiErrorMessage(e, "Could not delete project"));
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold">Projects</h1>
          <p className="text-sm text-muted-foreground">Projects you have access to.</p>
        </div>
        {user?.role === "admin" && <CreateProjectDialog />}
      </div>

      <div className="flex items-center gap-2">
        <Input
          placeholder="Search projects..."
          value={q}
          onChange={(e) => setQ(e.target.value)}
          className="max-w-xs"
        />
      </div>

      <div className="rounded-lg border">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead className="w-16">#</TableHead>
              <TableHead>Name</TableHead>
              <TableHead>Description</TableHead>
              <TableHead className="w-24">Members</TableHead>
              <TableHead>Created</TableHead>
              <TableHead className="w-24" />
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading && (
              <TableRow>
                <TableCell colSpan={6} className="text-center text-muted-foreground py-8">
                  Loading…
                </TableCell>
              </TableRow>
            )}
            {!isLoading && data?.items.length === 0 && (
              <TableRow>
                <TableCell colSpan={6} className="text-center text-muted-foreground py-8">
                  No projects yet. Create your first one.
                </TableCell>
              </TableRow>
            )}
            {data?.items.map((p) => (
              <TableRow key={p.id}>
                <TableCell className="text-muted-foreground">{p.id}</TableCell>
                <TableCell className="font-medium">{p.name}</TableCell>
                <TableCell className="text-muted-foreground max-w-md truncate">
                  {p.description || "—"}
                </TableCell>
                <TableCell className="text-muted-foreground">
                  {p.member_ids?.length ?? 0}
                </TableCell>
                <TableCell className="text-muted-foreground">
                  {new Date(p.created_at).toLocaleDateString()}
                </TableCell>
                <TableCell>
                  {user?.role === "admin" && (
                    <Button variant="ghost" size="sm" onClick={() => handleDelete(p.id)}>
                      Delete
                    </Button>
                  )}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </div>
    </div>
  );
}
