import { createApi, fetchBaseQuery } from "@reduxjs/toolkit/query/react";
import { BASE_URL } from "./config";

export const complaintsApi = createApi({
  reducerPath: "complaintsApi",
  baseQuery: fetchBaseQuery({ baseUrl: BASE_URL }),
  tagTypes: ["Complaint", "Metrics"],
  endpoints: (builder) => ({
    getComplaints: builder.query({
      query: (params = {}) => ({
        url: "/complaints",
        params,
      }),
      providesTags: (result) =>
        result
          ? [
              ...result.items.map(({ id }) => ({ type: "Complaint", id })),
              { type: "Complaint", id: "LIST" },
            ]
          : [{ type: "Complaint", id: "LIST" }],
    }),
    getComplaint: builder.query({
      query: (id) => `/complaints/${id}`,
      providesTags: (result, error, id) => [{ type: "Complaint", id }],
    }),
    createComplaint: builder.mutation({
      query: (body) => ({
        url: "/complaints",
        method: "POST",
        body,
      }),
      invalidatesTags: [{ type: "Complaint", id: "LIST" }, "Metrics"],
    }),
    updateComplaint: builder.mutation({
      query: ({ id, ...body }) => ({
        url: `/complaints/${id}`,
        method: "PATCH",
        body,
      }),
      invalidatesTags: (result, error, { id }) => [
        { type: "Complaint", id },
        { type: "Complaint", id: "LIST" },
        "Metrics",
      ],
    }),
    reanalyzeComplaint: builder.mutation({
      query: (id) => ({
        url: `/complaints/${id}/analyze`,
        method: "POST",
      }),
      invalidatesTags: (result, error, id) => [{ type: "Complaint", id }],
    }),
    reviewDuplicate: builder.mutation({
      query: ({ complaintId, dupId, confirmed }) => ({
        url: `/complaints/${complaintId}/duplicates/${dupId}/review`,
        method: "POST",
        body: { confirmed },
      }),
      invalidatesTags: (result, error, { complaintId }) => [
        { type: "Complaint", id: complaintId },
      ],
    }),
    createCapa: builder.mutation({
      query: ({ complaintId, ...body }) => ({
        url: `/complaints/${complaintId}/capa`,
        method: "POST",
        body,
      }),
      invalidatesTags: (result, error, { complaintId }) => [
        { type: "Complaint", id: complaintId },
      ],
    }),
    getMetrics: builder.query({
      query: () => "/dashboard/metrics",
      providesTags: ["Metrics"],
    }),
  }),
});

export const {
  useGetComplaintsQuery,
  useGetComplaintQuery,
  useCreateComplaintMutation,
  useUpdateComplaintMutation,
  useReanalyzeComplaintMutation,
  useReviewDuplicateMutation,
  useCreateCapaMutation,
  useGetMetricsQuery,
} = complaintsApi;
