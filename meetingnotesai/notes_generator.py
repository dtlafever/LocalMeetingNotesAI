"""Meeting notes generation module using local LLM."""

from typing import Dict
import ollama
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

console = Console()


class NotesGenerator:
    """Generates structured meeting notes from transcripts using local LLM."""

    def __init__(self, model: str = "llama3.2"):
        """
        Initialize the notes generator.

        Args:
            model: Ollama model to use for generation (e.g., llama3.2, mistral, phi3)
        """
        self.model = model

        # Check if Ollama is available
        try:
            ollama.list()
            console.print(f"[green]Connected to Ollama (using model: {model})[/green]")
        except Exception as e:
            console.print(f"[red]Error: Could not connect to Ollama: {e}[/red]")
            console.print(
                "[yellow]Please ensure Ollama is installed and running:[/yellow]"
            )
            console.print("  Visit: https://ollama.ai")
            console.print(f"  Run: ollama pull {model}")
            raise

    def generate_notes(self, transcript: str) -> str:
        """
        Generate structured meeting notes from a transcript.

        Args:
            transcript: Full meeting transcript text

        Returns:
            Formatted meeting notes in markdown
        """
        console.print("[cyan]Generating meeting notes...[/cyan]")

        prompt = self._create_notes_prompt(transcript)

        notes = ""
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Processing transcript with LLM...", total=None)

            try:
                response = ollama.generate(
                    model=self.model,
                    prompt=prompt,
                    options={
                        "temperature": 0.3,
                        "top_p": 0.9,
                    },
                )
                notes = response["response"]
                progress.update(task, completed=True)

            except Exception as e:
                progress.update(task, completed=True)
                console.print(f"[red]Error generating notes: {e}[/red]")
                raise

        console.print("[green]Meeting notes generated successfully[/green]")
        return notes

    def _create_notes_prompt(self, transcript: str) -> str:
        """
        Create the prompt for the LLM to generate meeting notes.

        Args:
            transcript: Meeting transcript

        Returns:
            Formatted prompt string
        """
        prompt = f"""You are an expert meeting note-taker. Based on the following meeting transcript, create comprehensive meeting notes in markdown format.

Your notes should include:

1. **Meeting Summary**: A brief 2-3 sentence overview of the meeting
2. **Key Discussion Points**: Main topics discussed with details
3. **Decisions Made**: Any decisions or conclusions reached
4. **Action Items**: Specific tasks with assigned people (if mentioned)
5. **Important Information**: Key facts, figures, or deadlines mentioned
6. **Follow-up Items**: Topics that need further discussion

Format the output in clean markdown. Be concise but thorough. If speakers are identified, attribute key points to them.

TRANSCRIPT:
---
{transcript}
---

MEETING NOTES:"""

        return prompt

    def generate_summary(self, transcript: str) -> str:
        """
        Generate a quick summary of the meeting.

        Args:
            transcript: Full meeting transcript text

        Returns:
            Brief summary text
        """
        console.print("[cyan]Generating quick summary...[/cyan]")

        prompt = f"""Provide a brief 2-3 sentence summary of this meeting transcript:

{transcript[:3000]}...

SUMMARY:"""

        try:
            response = ollama.generate(
                model=self.model, prompt=prompt, options={"temperature": 0.3}
            )
            summary = response["response"]
            console.print("[green]Summary generated[/green]")
            return summary

        except Exception as e:
            console.print(f"[red]Error generating summary: {e}[/red]")
            return "Summary generation failed."
