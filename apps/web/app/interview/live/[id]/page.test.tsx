import React from "react";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import LiveInterviewPage from "./page";

const mocks = vi.hoisted(() => ({
  apiInterviewService: {
    endInterview: vi.fn(),
    getInterview: vi.fn(),
    getSTTProvider: vi.fn(),
  },
  connectWebSocket: vi.fn(),
  disconnectWebSocket: vi.fn(),
  getAuthToken: vi.fn(),
  joinAgora: vi.fn(),
  leaveAgora: vi.fn(),
  muteAgora: vi.fn(),
  resetInterview: vi.fn(),
  routerPush: vi.fn(),
  setInterviewPhase: vi.fn(),
  setSessionId: vi.fn(),
  unmuteAgora: vi.fn(),
}));

vi.mock("next/navigation", () => ({
  useParams: () => ({ id: "interview-123" }),
  useRouter: () => ({ push: mocks.routerPush }),
}));

vi.mock("@/features/interview", () => ({
  apiInterviewService: mocks.apiInterviewService,
  getAuthToken: mocks.getAuthToken,
  useInterviewStore: () => ({
    resetInterview: mocks.resetInterview,
    setInterviewPhase: mocks.setInterviewPhase,
    setSessionId: mocks.setSessionId,
  }),
}));

vi.mock("@/features/realtime-media/useInterviewWebSocket", () => ({
  useInterviewWebSocket: () => ({
    connect: mocks.connectWebSocket,
    disconnect: mocks.disconnectWebSocket,
    isConnected: false,
    isConnecting: false,
    metrics: null,
    transcripts: [],
  }),
}));

vi.mock("@/features/realtime-media/useAgoraVoice", () => ({
  useAgoraVoice: () => ({
    audioLevel: 0,
    error: null,
    isMuted: false,
    join: mocks.joinAgora,
    leave: mocks.leaveAgora,
    mute: mocks.muteAgora,
    networkQuality: null,
    remoteUsers: [],
    state: "idle",
    unmute: mocks.unmuteAgora,
  }),
}));

vi.mock("@/features/realtime-media/speechProviders", () => ({
  BrowserSpeechSynthesisProvider: class {
    supported = false;
    voices = [];
    stop = vi.fn();
  },
  RecordedAudioSpeechRecognitionProvider: class {
    supported = false;
    start = vi.fn();
    stop = vi.fn();
  },
}));

vi.mock("@/features/interview/VoiceOrb", () => ({
  VoiceOrb: () => null,
}));

describe("live interview completion", () => {
  let resolveAgoraCleanup: (() => void) | undefined;

  beforeEach(() => {
    vi.clearAllMocks();
    vi.stubGlobal("React", React);
    mocks.apiInterviewService.endInterview.mockResolvedValue(undefined);
    mocks.apiInterviewService.getInterview.mockResolvedValue({
      interviewType: "technical",
      isDemo: false,
    });
    mocks.apiInterviewService.getSTTProvider.mockResolvedValue("browser");
    mocks.getAuthToken.mockResolvedValue(null);
    mocks.leaveAgora.mockImplementation(
      () => new Promise<void>((resolve) => {
        resolveAgoraCleanup = resolve;
      }),
    );
    vi.spyOn(window, "confirm").mockReturnValue(true);
    Object.defineProperty(HTMLElement.prototype, "scrollIntoView", {
      configurable: true,
      value: vi.fn(),
    });
  });

  afterEach(() => {
    vi.restoreAllMocks();
    vi.unstubAllGlobals();
  });

  it("navigates to the captured interview id before Agora cleanup settles", async () => {
    render(<LiveInterviewPage />);
    const endButton = await screen.findByRole("button", { name: "End Interview" });

    try {
      fireEvent.click(endButton);
      await waitFor(() => {
        expect(mocks.routerPush).toHaveBeenCalledWith(
          "/interview/complete/interview-123",
        );
      }, { timeout: 1_000 });
    } finally {
      resolveAgoraCleanup?.();
    }

    expect(mocks.apiInterviewService.endInterview).toHaveBeenCalledWith("interview-123");
    expect(mocks.resetInterview).toHaveBeenCalledOnce();
    expect(mocks.routerPush.mock.invocationCallOrder[0]).toBeLessThan(
      mocks.resetInterview.mock.invocationCallOrder[0],
    );
  });
});
