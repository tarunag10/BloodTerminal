import json,subprocess
def call(*args):
    p=subprocess.run(["./app","run",*args],capture_output=True,text=True,timeout=10)
    return p.returncode,json.loads(p.stdout)
code,result=call("2000","/usr/bin/printf","%s","literal; $HOME")
assert code==0 and result["stdout"]=="literal; $HOME" and result["status"]=="code(0)",result
code,result=call("2000","/usr/bin/false")
assert code==0 and result["status"]=="code(1)",result
code,result=call("10","/usr/bin/sleep","2")
assert (result["timed_out"] or code==2) and result["elapsed_ms"]<2000,result
code,result=call("2000","printf")
assert code==2 and not result["ok"],result
print("real process runner integration passed")
