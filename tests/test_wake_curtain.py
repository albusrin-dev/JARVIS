from PyQt6.QtWidgets import QApplication, QWidget

from gui.app.main_window import WakeCurtain


def test_wake_curtain_reveal_and_interrupted_sleep():
    app = QApplication.instance() or QApplication([])
    window = QWidget()
    window.setStyleSheet("background: white")
    window.resize(320, 240)
    window.show()
    curtain = WakeCurtain(window)
    curtain.set_awake(False)
    app.processEvents()
    assert window.grab().toImage().pixelColor(160, 120).value() == 0

    curtain.set_awake(True)
    assert curtain.animation.duration() == 2000
    curtain.animation.setCurrentTime(400)
    color = window.grab().toImage().pixelColor(160, 120)
    assert color.red() > color.green()
    curtain.animation.setCurrentTime(2000)
    assert curtain.isHidden()
    assert window.grab().toImage().pixelColor(160, 120).value() == 255

    curtain.set_awake(False)
    curtain.animation.setCurrentTime(100)
    progress = curtain.progress
    curtain.set_awake(True)
    assert curtain.animation.duration() == 360
    assert curtain.animation.startValue() == progress
    curtain.animation.setCurrentTime(360)
    assert curtain.isHidden()
    window.close()

def test_phrase_wake_leaves_greeting_to_the_opening_utterance(monkeypatch):
    import asyncio
    from types import SimpleNamespace
    from unittest.mock import AsyncMock, Mock

    import main

    async def scenario():
        ui = SimpleNamespace(auth_locked=False, muted=False, set_state=Mock(),
                             set_wake_visual=Mock(), write_log=Mock())
        jarvis = SimpleNamespace(
            ui=ui, _awake=False, _briefing_sent=False, session=object(),
            _loop=asyncio.get_running_loop(), _send_clap_welcome=AsyncMock(),
        )
        main.JarvisLive.wake(jarvis, "wake word")
        assert jarvis._awake
        ui.set_wake_visual.assert_called_once_with(True)
        jarvis._send_clap_welcome.assert_not_called()

        monkeypatch.setattr(main, "get_brief_enabled", lambda: False)
        jarvis._awake = False
        main.JarvisLive.wake(jarvis, "double clap")
        main.JarvisLive.wake(jarvis, "double clap")
        await asyncio.sleep(0)
        jarvis._send_clap_welcome.assert_awaited_once()

    asyncio.run(scenario())
