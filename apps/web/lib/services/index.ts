import {
  apiInterviewService,
  setAuthToken,
  setAuthTokenProvider,
} from "@/features/interview/apiInterviewService";

export { setAuthToken, setAuthTokenProvider };
export const interviewService = apiInterviewService;

export type { InterviewService } from "@/features/interview/interviewService.types";
