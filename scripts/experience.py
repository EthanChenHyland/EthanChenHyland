"""Education and experience timeline, edited by hand in profile.json."""
from svg import line, rect, text, write_pair


def draw_experience(entries, out):
    body = ''
    for i, entry in enumerate(entries):
        y = 16 + i*48
        if i < len(entries)-1:
            body += line(130, y, 130, y+40)
        body += text(0, y, entry['when'], 10, 'muted') + rect(127, y-7, 6, 6)
        body += text(154, y, entry['title'], 13) + text(154, y+18, entry['detail'], 11, 'muted')
    description = ' '.join(f'{e["when"]}: {e["title"]}. {e["detail"]}' for e in entries)
    write_pair(out, 'experience', 'Education and experience', description, max(24, 48*len(entries)-4), body)
    return description
