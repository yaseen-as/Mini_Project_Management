import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import type { Page, Project, Task, TaskStatus, User, UserRole } from "@/types/api";

export function useUsers(page = 1, size = 100) {
  return useQuery({
    queryKey: ["users", page, size],
    queryFn: async () => {
      const { data } = await api.get<Page<User>>("/api/v1/users", { params: { page, size } });
      return data;
    },
  });
}

export function useCreateUser() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (payload: {
      name: string;
      email: string;
      password: string;
      role: UserRole;
    }) => {
      const { data } = await api.post<User>("/api/v1/users", payload);
      return data;
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ["users"] }),
  });
}

export function useProjects(params: { page?: number; size?: number; q?: string } = {}) {
  const { page = 1, size = 50, q } = params;
  return useQuery({
    queryKey: ["projects", page, size, q ?? ""],
    queryFn: async () => {
      const { data } = await api.get<Page<Project>>("/api/v1/projects", {
        params: { page, size, q: q || undefined },
      });
      return data;
    },
  });
}

export function useCreateProject() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (payload: {
      name: string;
      description?: string;
      member_ids?: number[];
    }) => {
      const { data } = await api.post<Project>("/api/v1/projects", payload);
      return data;
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ["projects"] }),
  });
}

export function useDeleteProject() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (id: number) => {
      await api.delete(`/api/v1/projects/${id}`);
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ["projects"] }),
  });
}

export interface TaskFilters {
  project_id?: number;
  status?: TaskStatus;
  assigned_to?: number;
  page?: number;
  size?: number;
}

export function useTasks(filters: TaskFilters = {}) {
  return useQuery({
    queryKey: ["tasks", filters],
    queryFn: async () => {
      const { data } = await api.get<Page<Task>>("/api/v1/tasks", {
        params: {
          page: filters.page ?? 1,
          size: filters.size ?? 50,
          project_id: filters.project_id,
          status: filters.status,
          assigned_to: filters.assigned_to,
        },
      });
      return data;
    },
  });
}

export function useCreateTask() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (payload: {
      title: string;
      description?: string;
      project_id: number;
      assigned_to?: number | null;
      due_date?: string | null;
      status?: TaskStatus;
    }) => {
      const { data } = await api.post<Task>("/api/v1/tasks", payload);
      return data;
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ["tasks"] }),
  });
}

export function useUpdateTaskStatus() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async ({ id, status }: { id: number; status: TaskStatus }) => {
      const { data } = await api.patch<Task>(`/api/v1/tasks/${id}/status`, { status });
      return data;
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ["tasks"] }),
  });
}
