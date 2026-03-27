import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import api from "./client";
import type {
  Application,
  ApplicationCreate,
  MatchRun,
  MatchTriggerResponse,
} from "../types";

export function useApplications() {
  return useQuery<Application[]>({
    queryKey: ["applications"],
    queryFn: async () => {
      const { data } = await api.get("/applications");
      return data;
    },
  });
}

export function useApplication(id: string | undefined) {
  return useQuery<Application>({
    queryKey: ["applications", id],
    queryFn: async () => {
      const { data } = await api.get(`/applications/${id}`);
      return data;
    },
    enabled: !!id,
  });
}

export function useCreateApplication() {
  const queryClient = useQueryClient();
  return useMutation<Application, Error, ApplicationCreate>({
    mutationFn: async (payload) => {
      const { data } = await api.post("/applications", payload);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["applications"] });
    },
  });
}

export function useUpdateApplication() {
  const queryClient = useQueryClient();
  return useMutation<
    Application,
    Error,
    { id: string; data: Partial<ApplicationCreate> }
  >({
    mutationFn: async ({ id, data: payload }) => {
      const { data } = await api.put(`/applications/${id}`, payload);
      return data;
    },
    onSuccess: (_data, variables) => {
      queryClient.invalidateQueries({
        queryKey: ["applications", variables.id],
      });
      queryClient.invalidateQueries({ queryKey: ["applications"] });
    },
  });
}

export function useDeleteApplication() {
  const queryClient = useQueryClient();
  return useMutation<void, Error, string>({
    mutationFn: async (id) => {
      await api.delete(`/applications/${id}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["applications"] });
    },
  });
}

export function useTriggerMatching() {
  const queryClient = useQueryClient();
  return useMutation<MatchTriggerResponse, Error, string>({
    mutationFn: async (appId) => {
      const { data } = await api.post(`/applications/${appId}/match`);
      return data;
    },
    onSuccess: (_data, appId) => {
      queryClient.invalidateQueries({
        queryKey: ["applications", appId, "matches"],
      });
      queryClient.invalidateQueries({
        queryKey: ["applications", appId],
      });
    },
  });
}

export function useApplicationMatches(appId: string | undefined) {
  return useQuery<MatchRun[]>({
    queryKey: ["applications", appId, "matches"],
    queryFn: async () => {
      const { data } = await api.get(`/applications/${appId}/matches`);
      return data;
    },
    enabled: !!appId,
    refetchInterval: (query) => {
      const runs = query.state.data;
      if (!runs || runs.length === 0) return false;
      const latest = runs[0];
      if (latest.status === "pending" || latest.status === "running") {
        return 2000;
      }
      return false;
    },
  });
}

export function useMatchRun(runId: string | undefined) {
  return useQuery<MatchRun>({
    queryKey: ["matchRuns", runId],
    queryFn: async () => {
      const { data } = await api.get(`/matches/runs/${runId}`);
      return data;
    },
    enabled: !!runId,
  });
}
