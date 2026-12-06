import hashlib, os, sys, json
def stream(seed):
    i=0
    while True:
        yield from hashlib.sha256(seed + i.to_bytes(4,'big')).digest()
        i+=1
def generate(challenge_id_hex, outdir):
    seed=bytes.fromhex(challenge_id_hex)
    S=stream(seed)
    def draw(n): return bytes(next(S) for _ in range(n))
    nFiles=6+(draw(1)[0]%5)
    os.makedirs(outdir, exist_ok=True)
    files={}
    for idx in range(nFiles):
        t=draw(1)[0]%8
        h=draw(4).hex()
        if t==0:
            n=draw(1)[0]%100
            content=f"export function f_{h}(x) {{\n  return x + {n};\n}}\n"
            name=f"mod{idx}_{h}.js"
        elif t==1:
            s=draw(12).hex()
            content=f'const api_key = "sk-{s}";\nexport const keyLength = api_key.length;\n'
            name=f"mod{idx}_{h}.js"
        elif t==2:
            content=f'export function load_{h}() {{\n  try {{\n    return JSON.parse("{{}}");\n  }} catch (e) {{}}\n}}\n'
            name=f"mod{idx}_{h}.js"
        elif t==3:
            content=f'export function save_{h}(v) {{\n  try {{\n    return JSON.stringify(v);\n  }} catch (e) {{\n    console.log("save failed");\n  }}\n}}\n'
            name=f"mod{idx}_{h}.js"
        elif t==4:
            k=draw(1)[0]%10
            content=f'export function trace_{h}() {{\n  console.log("trace {k}");\n  // TODO: refine trace {k}\n  return {k};\n}}\n'
            name=f"mod{idx}_{h}.js"
        elif t==5:
            n=draw(1)[0]%100
            lines=[f"export function compute_{h}(a) {{"]+[f"  a += {n};"]*70+["  return a;","}"]
            content="\n".join(lines)+"\n"
            name=f"mod{idx}_{h}.js"
        elif t==6:
            content="\n".join(f"// filler line {i}" for i in range(1,511))+"\n"
            name=f"mod{idx}_{h}.js"
        else:
            k=draw(1)[0]%10
            content=f'import assert from "node:assert";\nconsole.log("test {k}");\nassert.equal(1 + 1, 2);\n'
            name=f"mod{idx}_{h}.test.js"
        files[name]=content
        open(os.path.join(outdir,name),'w',newline='\n').write(content)
    manifest=[]
    for name in sorted(files):
        b=files[name].encode()
        manifest.append({"path":name,"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
    return manifest
if __name__=="__main__":
    cid=sys.argv[1]; outdir=sys.argv[2]
    m=generate(cid,outdir)
    print(json.dumps(m,indent=1))
