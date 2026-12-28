
"""
KIRO Conversational System 2.0
Separates live vision from saved camera memories.

Safety:
- No motor commands.
- No actuator commands.
- No hardware movement.
"""

from datetime import datetime
from sound_system import KiroSound
from kiro_memory import KiroMemory


class KiroChat:

    def __init__(self):
        print("[KIRO] Starting conversational system...")

        self.voice = KiroSound(speed=155, volume=100)
        self.memory = KiroMemory()
        self.running = True

        print("[KIRO] Voice system ready.")
        print("[KIRO] Memory system ready.")
        print("[KIRO] Live vision is not connected to chat yet.")

    def speak(self, message):
        print(f"\nKIRO: {message}\n")
        self.voice.speak(message)

    def get_memory_summary(self):
        return self.memory.summary()

    def recent_memories(self):
        observations = self.memory.recent_observations(5)

        if not observations:
            return "I haven't saved any camera observations yet."

        response = "These are things I remember seeing previously. "

        for observation in observations:
            description = observation.get(
                "description",
                "Something was observed."
            )
            timestamp = observation.get("time", "")

            response += description

            if timestamp:
                try:
                    recorded = datetime.fromisoformat(timestamp)
                    response += (
                        " This was recorded on "
                        + recorded.astimezone().strftime(
                            "%B %d at %I:%M %p"
                        )
                        + ". "
                    )
                except ValueError:
                    response += ". "

        return response

    def search_object(self, object_name):
        observations = self.memory.object_history(object_name)

        if not observations:
            return (
                f"I don't have any saved memories of "
                f"a {object_name}."
            )

        latest = observations[-1]

        try:
            recorded = datetime.fromisoformat(
                latest["time"]
            ).astimezone().strftime("%B %d at %I:%M %p")
        except (ValueError, KeyError):
            recorded = "an unknown time"

        return (
            f"I remember seeing a {object_name}. "
            f"I have {len(observations)} saved observations "
            f"containing it. The latest was recorded on {recorded}. "
            f"This does not mean I can see it right now."
        )

    def answer(self, question):
        question = question.strip()
        lower = question.lower()

        if not question:
            return "I didn't hear a question."

        if lower in ("hello", "hi", "hey"):
            return "Hello. I am KIRO. My systems are online."

        if "who are you" in lower:
            return (
                "I am KIRO, your robotic assistant. "
                "My vision, memory and voice systems "
                "are being developed."
            )

        if "what can you do" in lower:
            return (
                "I can speak and search my saved camera observations. "
                "My live vision is not yet connected to this conversation."
            )

        if "what am i looking at" in lower or "what do you see right now" in lower:
            return (
                "I cannot confirm what is in front of me right now. "
                "My live camera feed is not connected to my conversational system."
            )

        if "what did you see" in lower:
            return self.recent_memories()

        if "recent" in lower and ("memory" in lower or "observation" in lower):
            return self.recent_memories()

        if "memory summary" in lower or "memory status" in lower:
            return self.get_memory_summary()

        if lower.startswith("did you see "):
            object_name = question[12:].strip(" ?.!")

            if object_name:
                return self.search_object(object_name)

        if lower.startswith("have you seen "):
            object_name = question[14:].strip(" ?.!")

            if object_name:
                return self.search_object(object_name)

        if lower.startswith("search memory for "):
            object_name = question[18:].strip(" ?.!")

            if object_name:
                return self.search_object(object_name)

        if "time" in lower:
            current_time = datetime.now().astimezone()
            return (
                "The current time is "
                + current_time.strftime("%I:%M %p")
            )

        if "memory" in lower or "remember" in lower:
            return self.get_memory_summary()

        return (
            "My general artificial intelligence connection "
            "is not configured yet. I can answer questions "
            "about my saved observations and system."
        )

    def run(self):
        self.speak(
            "Hello. I am KIRO. "
            "My conversational system is online."
        )

        print("=" * 48)
        print("KIRO CONVERSATIONAL SYSTEM 2.0")
        print("Type 'help' for commands.")
        print("Type 'exit' to shut down.")
        print("=" * 48)

        while self.running:
            try:
                question = input("\nYOU: ").strip()

                if question.lower() in ("exit", "quit", "shutdown"):
                    self.speak("Goodbye. Shutting down my conversation.")
                    self.running = False
                    break

                if question.lower() == "help":
                    print("""
AVAILABLE COMMANDS:

hello
who are you
what can you do
what did you see
what do you see right now
show recent memories
memory summary
did you see bottle
search memory for person
what time is it
exit

NOTE:
"What did you see" searches past memories.
"What do you see right now" requires live vision.
""")
                    continue

                response = self.answer(question)
                self.speak(response)

            except KeyboardInterrupt:
                self.running = False
                print("\n[KIRO] Conversation interrupted.")

            except Exception as error:
                print("[KIRO ERROR]", repr(error))

        self.voice.shutdown()
        print("[KIRO] Conversational system stopped.")


if __name__ == "__main__":
    kiro = KiroChat()

    try:
        kiro.run()
    finally:
        kiro.voice.shutdown()
