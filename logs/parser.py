import re
from datetime import datetime
from .models import LogEntry

pattern = r'(?P<ip>\S+) \S+ \S+ \[(?P<time>.*?)\] "(?P<method>\S+) (?P<url>\S+)'

def parse_line(line):
    match = re.match(pattern, line)

    if match:
        data = match.groupdict()

        timestamp = datetime.strptime(
            data['time'],
            "%d/%b/%Y:%H:%M:%S"
        )

        LogEntry.objects.create(
            ip=data['ip'],
            timestamp=timestamp,
            method=data['method'],
            url=data['url']
        )