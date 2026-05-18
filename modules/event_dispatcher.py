import time

from modules.state_manager import state





def publish_command(source: str, command: str, payload: dict | None = None) -> dict:

    packet = {

        "source": source,

        "command": command,

        "payload": payload or {},

        "timestamp": time.time(),

    }

    history = list(state.get("command_history") or [])

    history.append(packet)

    state.update(

        last_command=packet,

        command_history=history[-50:],

    )

    return packet

