from app.services import gemini_connection


def test_connection_check_uses_gemini_and_only_reports_status(monkeypatch, capsys):
    captured = {}

    async def fake_generate(system_prompt, user_prompt):
        captured["system_prompt"] = system_prompt
        captured["user_prompt"] = user_prompt
        return "OK"

    monkeypatch.setattr(gemini_connection, "_generate_gemini_text", fake_generate)

    assert gemini_connection.main() == 0
    output = capsys.readouterr()

    assert "Gemini API connection successful." in output.out
    assert output.err == ""
    assert "OK" not in output.out
    assert "Gemini API connection" in captured["user_prompt"]


def test_connection_check_prints_sanitized_configuration_error(monkeypatch, capsys):
    async def fail_generate(system_prompt, user_prompt):
        raise gemini_connection.LLMConfigurationError(
            "Google rejected GEMINI_API_KEY. Verify it in Google AI Studio."
        )

    monkeypatch.setattr(gemini_connection, "_generate_gemini_text", fail_generate)

    assert gemini_connection.main() == 1
    output = capsys.readouterr()

    assert "Google rejected GEMINI_API_KEY" in output.err
    assert "Verify it in Google AI Studio." in output.err
