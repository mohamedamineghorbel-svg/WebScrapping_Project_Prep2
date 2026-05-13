import sys
with open('app.py', 'r', encoding='utf-8') as f:
    text = f.read()

non_ascii = set()
for char in text:
    if ord(char) > 127:
        non_ascii.add(char)

print(non_ascii)
