# Claude Code ↔ MiMo

Claude Code can be pointed at any Anthropic-compatible endpoint. MiMo provides one out of the box.

## Configuration

```bash
export ANTHROPIC_API_KEY="$MIMO_API_KEY"
export ANTHROPIC_BASE_URL="https://api.xiaomimimo.com/anthropic"
export ANTHROPIC_MODEL="MiMo-V2.5-Pro"
claude
```

## Notes

- Use `MiMo-V2.5-Pro` for tool-using sessions; it has the strongest Agent / Coding scores in the V2.5 series.
- Off-peak hours (00:00–08:00 Beijing time) bill at 0.8x. For batch automation, schedule cron jobs in this window.
- TTS models (V2.5-TTS-VoiceClone, VoiceDesign, regular) are free during the MiMo Orbit campaign and do not consume Token Plan credits.
