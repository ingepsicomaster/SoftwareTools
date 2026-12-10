### draws the architecture diagram of problem 2 as an svg file
W,H=150,92
def X(c): return 10+c*165
Y={'A':42,'B':168,'C':338,'D':462}
STYLE={
    'step':('#f3f0ff','#6c5ce7'),
    'store':('#fff4d6','#b8860b'),
    'ai':('#e3f0ff','#2c6fbb'),
    'fail':('#fde2e2','#c0392b'),
    'mon':('#eeeeee','#555555'),
    'user':('#e8f8ef','#1e8449'),
}
parts=[]
def box(c,r,title,lines,style='step'):
    fill,stroke=STYLE[style]
    x,y=X(c),Y[r]
    rx=18 if style=='user' else 6
    parts.append(f'<rect x="{x}" y="{y}" width="{W}" height="{H}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>')
    off=0
    if style=='store':
        parts.append(f'<path d="M{x} {y+6} Q{x+W/2} {y+14} {x+W} {y+6}" fill="none" stroke="{stroke}" stroke-width="1"/>')
        off=5
    parts.append(f'<text x="{x+W/2}" y="{y+19+off}" class="t">{title}</text>')
    for i,l in enumerate(lines):
        parts.append(f'<text x="{x+W/2}" y="{y+35+off+i*13}" class="l">{l}</text>')
def line(pts,label=None,lx=None,ly=None,dash=False,color='#333'):
    d='M'+' L'.join(f'{a} {b}' for a,b in pts)
    da=' stroke-dasharray="5 4"' if dash else ''
    parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.4"{da} marker-end="url(#arr)"/>')
    if label:
        parts.append(f'<text x="{lx}" y="{ly}" class="lab" fill="{color}">{label}</text>')
def right(c,r): return (X(c)+W,Y[r]+H/2)
def left(c,r): return (X(c),Y[r]+H/2)
def top(c,r,dx=0): return (X(c)+W/2+dx,Y[r])
def bottom(c,r,dx=0): return (X(c)+W/2+dx,Y[r]+H)

### lanes
parts.append('<rect x="3" y="5" width="994" height="268" rx="8" fill="#fafaf5" stroke="#999"/>')
parts.append('<text x="12" y="24" class="lane">1. DOCUMENT INGESTION PIPELINE (batch every hour + events)</text>')
parts.append('<rect x="3" y="300" width="994" height="268" rx="8" fill="#f5f9fc" stroke="#999"/>')
parts.append('<text x="12" y="320" class="lane">2. RAG QUESTION ANSWERING (online, a few seconds)</text>')

### ingestion, row A left to right
box(0,'A','Sources',['SharePoint / OneDrive','PDF, Word, Excel','Confluence KB articles','owners upload here'],'user')
box(1,'A','Sync job + webhooks',['finds new, updated','and deleted files','compares file hash','with the registry'])
box(2,'A','Raw storage (S3)',['original files','versioning on','prefix by source/date','never changed'],'store')
box(3,'A','Queue (SQS)',['1 message per','document change','workers scale out','retry 3 times'])
box(4,'A','Extraction workers',['PDF: pdfplumber, OCR','Word: python-docx','Excel: rows to text','KB: HTML to text'])
box(5,'A','Dead-letter queue',['files that failed 3 tries','go to a quarantine','bucket with the error','for manual review'],'fail')
### ingestion, row B right to left
box(4,'B','Clean + preprocess',['remove headers, footers','fix spaces and encoding','mask personal data','drop empty or duplicate'])
box(3,'B','Chunking',['~500 tokens','50 tokens overlap','split by headings','keep title + page'])
box(2,'B','Embedding service',['same model always','batch calls','retry with backoff','wait in queue if down'],'ai')
box(1,'B','Vector DB',['pgvector, upsert by id','chunk text + vector','metadata: doc_id, title,','page, version, access'],'store')
box(0,'B','Document registry',['(Postgres)','doc_id, version, hash,','status, owner, groups','last processed date'],'store')
box(5,'B','Monitoring',['CloudWatch dashboard','run logs, errors, cost','latency, feedback','alerts to Slack'],'mon')

line([right(0,'A'),left(1,'A')])
line([right(1,'A'),left(2,'A')])
line([right(2,'A'),left(3,'A')])
line([right(3,'A'),left(4,'A')])
line([right(4,'A'),left(5,'A')],None,dash=True,color='#c0392b')
line([bottom(4,'A'),top(4,'B')])
line([left(4,'B'),right(3,'B')])
line([left(3,'B'),right(2,'B')])
line([left(2,'B'),right(1,'B')])
### registry <-> sync job
line([top(0,'B'),(X(0)+W/2,Y['A']+H+16),(X(1)+W/2-30,Y['A']+H+16),bottom(1,'A',-30)],'hash + version',X(0)+W/2+40,Y['A']+H+12,False,'#b8860b')
line([bottom(5,'A'),top(5,'B')],None,dash=True,color='#555')

### rag, row C left to right
box(0,'C','Employee',['web chat or Teams bot','asks a question','in plain English'],'user')
box(1,'C','API gateway',['SSO login (who is it?)','rate limit','question logged'])
box(2,'C','Query service',['clean the question','embed it with the','same embedding model'],'ai')
box(3,'C','Vector search',['top 5 chunks','filter by user access','score threshold','(+ keyword search)'])
box(4,'C','Prompt builder',['rules + context','+ question','"answer only from the','context, cite sources"'])
box(5,'C','LLM',['managed API','temperature 0','max tokens limit','timeout 20 s'],'ai')
box(5,'D','Answer check',['has sources?','sources were in context?','no: "I could not find it"','+ owner to contact'])

line([right(0,'C'),left(1,'C')])
line([right(1,'C'),left(2,'C')])
line([right(2,'C'),left(3,'C')])
line([right(3,'C'),left(4,'C')])
line([right(4,'C'),left(5,'C')])
line([bottom(5,'C'),top(5,'D')])
line([left(5,'D'),(X(0)+W/2,Y['D']+H/2),bottom(0,'C')],'answer + source links (document, page, link to file)',X(2)+20,Y['D']+H/2-6)
### vector db feeds the search
line([bottom(1,'B',30),(X(1)+W/2+30,288),(X(3)+W/2,288),top(3,'C')],'similarity search',X(2)+W/2,284,True,'#2c6fbb')
### logs from the answer to monitoring, along the right edge
line([right(5,'D'),(992,Y['D']+H/2),(992,Y['B']+H/2+20),(X(5)+W,Y['B']+H/2+20)],None,True,'#555')
parts.append(f'<text x="984" y="{Y["C"]-6}" class="lab" fill="#555" style="text-anchor:end">logs + thumbs up/down</text>')

svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 575" width="1000" height="575" font-family="Arial, Helvetica, sans-serif">
<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#333"/></marker></defs>
<style>.t{{font-size:12px;font-weight:bold;text-anchor:middle}} .l{{font-size:10.5px;text-anchor:middle;fill:#222}} .lane{{font-size:12.5px;font-weight:bold;fill:#444}} .lab{{font-size:10px;text-anchor:middle;font-style:italic}}</style>
{chr(10).join(parts)}
</svg>'''
open('architecture.svg','w',encoding='utf-8').write(svg)
print("architecture.svg written")
