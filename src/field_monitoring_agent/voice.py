"""Optional Korean voice input."""

from __future__ import annotations

from .console import C, line


def recognize_voice_ko(duration_sec: int = 10) -> str | None:
    """Record microphone audio and convert it to Korean text.

    This feature is optional because it depends on local audio device settings
    and external speech recognition packages.
    """

    try:
        import sounddevice as sd  # type: ignore
        import speech_recognition as sr  # type: ignore
    except ImportError as exc:
        print(f"{C.RED}음성 관련 라이브러리가 설치되어 있지 않습니다.{C.RESET}")
        print("아래 명령어로 설치하세요.")
        print(f"  {C.YELLOW}python -m pip install -e .[voice]{C.RESET}")
        print(f"{C.GRAY}상세 오류: {exc}{C.RESET}")
        return None

    recognizer = sr.Recognizer()
    sample_rate = 16000

    try:
        print()
        print(f"{C.CYAN}{line()}{C.RESET}")
        print(f"{C.BOLD}음성 명령 대기 중...{C.RESET}")
        print(f"{C.GRAY}예: 작업자A 상태를 휴가로 바꿔줘{C.RESET}")
        print(f"{C.YELLOW}{duration_sec}초 동안 녹음합니다. 말씀하세요.{C.RESET}")

        audio_np = sd.rec(
            int(duration_sec * sample_rate),
            samplerate=sample_rate,
            channels=1,
            dtype="int16",
        )
        sd.wait()

        print(f"{C.GRAY}음성 인식 중...{C.RESET}")

        raw_audio = audio_np.tobytes()
        audio_data = sr.AudioData(raw_audio, sample_rate, 2)
        text = recognizer.recognize_google(audio_data, language="ko-KR")

        print(f"{C.GREEN}인식 결과:{C.RESET} {text}")
        print(f"{C.CYAN}{line()}{C.RESET}")

        return str(text)

    except sr.UnknownValueError:
        print(f"{C.YELLOW}음성을 인식하지 못했습니다. CLI 입력으로 다시 시도하세요.{C.RESET}")
        return None
    except sr.RequestError as exc:
        print(f"{C.RED}음성 인식 서비스 요청 실패: {exc}{C.RESET}")
        print("네트워크가 불안정하면 CLI 입력을 사용하세요.")
        return None
    except Exception as exc:
        print(f"{C.RED}마이크 녹음 또는 음성 인식 오류: {exc}{C.RESET}")
        print("마이크 권한, 기본 입력 장치, 샘플레이트 설정을 확인하세요.")
        return None
