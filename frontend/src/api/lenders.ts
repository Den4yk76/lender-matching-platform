import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import api from "./client";
import type {
  Lender,
  ProgramCreate,
  Program,
  Tier,
  TierCreate,
} from "../types";

export function useLenders() {
  return useQuery<Lender[]>({
    queryKey: ["lenders"],
    queryFn: async () => {
      const { data } = await api.get("/lenders");
      return data;
    },
  });
}

export function useLender(id: string | undefined) {
  return useQuery<Lender>({
    queryKey: ["lenders", id],
    queryFn: async () => {
      const { data } = await api.get(`/lenders/${id}`);
      return data;
    },
    enabled: !!id,
  });
}

export function useUpdateLender() {
  const queryClient = useQueryClient();
  return useMutation<Lender, Error, { id: string; data: Partial<Lender> }>({
    mutationFn: async ({ id, data: payload }) => {
      const { data } = await api.put(`/lenders/${id}`, payload);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["lenders"] });
    },
  });
}

export function useCreateProgram() {
  const queryClient = useQueryClient();
  return useMutation<
    Program,
    Error,
    { lenderId: string; data: ProgramCreate }
  >({
    mutationFn: async ({ lenderId, data: payload }) => {
      const { data } = await api.post(
        `/lenders/${lenderId}/programs`,
        payload,
      );
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["lenders"] });
    },
  });
}

export function useUpdateProgram() {
  const queryClient = useQueryClient();
  return useMutation<
    Program,
    Error,
    { id: string; data: Partial<ProgramCreate> }
  >({
    mutationFn: async ({ id, data: payload }) => {
      const { data } = await api.put(`/lenders/programs/${id}`, payload);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["lenders"] });
    },
  });
}

export function useCreateTier() {
  const queryClient = useQueryClient();
  return useMutation<Tier, Error, { programId: string; data: TierCreate }>({
    mutationFn: async ({ programId, data: payload }) => {
      const { data } = await api.post(
        `/lenders/programs/${programId}/tiers`,
        payload,
      );
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["lenders"] });
    },
  });
}

export function useUpdateTier() {
  const queryClient = useQueryClient();
  return useMutation<
    Tier,
    Error,
    { id: string; data: Partial<TierCreate> }
  >({
    mutationFn: async ({ id, data: payload }) => {
      const { data } = await api.put(`/lenders/tiers/${id}`, payload);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["lenders"] });
    },
  });
}

export function useDeleteTier() {
  const queryClient = useQueryClient();
  return useMutation<void, Error, string>({
    mutationFn: async (id) => {
      await api.delete(`/lenders/tiers/${id}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["lenders"] });
    },
  });
}
