import queue
from unittest.mock import MagicMock

from cli import HermesCLI


def _make_cli_for_busy_mode(mode: str):
    cli = HermesCLI.__new__(HermesCLI)
    cli.busy_input_mode = mode
    cli._agent_running = True
    cli._pending_input = queue.Queue()
    cli._interrupt_queue = queue.Queue()
    cli.agent = MagicMock()
    cli.agent.steer.return_value = True
    return cli


def test_busy_input_mode_steer_routes_plain_text_to_agent_steer():
    cli = _make_cli_for_busy_mode("steer")

    handled = cli._route_busy_input_payload(
        payload="also check auth logs",
        text="also check auth logs",
        images=[],
    )

    assert handled is True
    cli.agent.steer.assert_called_once_with("also check auth logs")
    assert cli._pending_input.empty()
    assert cli._interrupt_queue.empty()


def test_busy_input_mode_steer_queues_image_payloads_for_next_turn():
    cli = _make_cli_for_busy_mode("steer")
    image_payload = ("check this screenshot", ["/tmp/screenshot.png"])

    handled = cli._route_busy_input_payload(
        payload=image_payload,
        text="check this screenshot",
        images=["/tmp/screenshot.png"],
    )

    assert handled is True
    cli.agent.steer.assert_not_called()
    assert cli._pending_input.get_nowait() == image_payload
    assert cli._interrupt_queue.empty()
