import re

with open('test_pipeline.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace common emojis used in the script
emojis_to_remove = ['🚀', '🧹', '✅', '🕷️', '🧠', '⚠️', '🛡️', '🥷', '♟️', '🎬', '🧪', '🏆', '💰', '❌']
for emoji in emojis_to_remove:
    content = content.replace(emoji + ' ', '')
    content = content.replace(emoji, '')

with open('test_pipeline.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Emojis removidos.")
