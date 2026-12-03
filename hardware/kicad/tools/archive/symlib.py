"""Tiny helpers to pull symbols out of .kicad_sym libraries (text slicing, no parsing of geometry)."""
import re, os
KSYM='/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols'
def _slice(text, start):
    depth=0; i=start
    while True:
        c=text[i]
        if c=='(': depth+=1
        elif c==')':
            depth-=1
            if depth==0: return text[start:i+1]
        elif c=='"':
            i+=1
            while text[i]!='"':
                if text[i]=='\\': i+=1
                i+=1
        i+=1
def get_symbol(libfile, name):
    text=open(libfile).read()
    m=re.search(r'\n\t\(symbol "%s"\n'%re.escape(name), text)
    if not m: raise KeyError(name)
    return _slice(text, m.start()+2)
def flatten(libfile, name):
    s=get_symbol(libfile,name)
    m=re.search(r'\(extends "([^"]+)"\)', s)
    if m:
        parent=flatten(libfile,m.group(1))
        # rename parent's unit symbols to child's name and take child's properties
        pn=m.group(1)
        parent=parent.replace('(symbol "%s_'%pn,'(symbol "%s_'%name,)
        parent=re.sub(r'^\(symbol "%s"'%re.escape(pn),'(symbol "%s"'%name,parent)
        # child's properties override
        props=re.findall(r'\t\t\(property "[^"]+" "[^"]*".*?\n\t\t\)\n',s,re.S)
        # keep it simple: use parent body with child's Value/Datasheet/Description
        for p in props:
            key=re.match(r'\t\t\(property "([^"]+)"',p).group(1)
            parent=re.sub(r'\t\t\(property "%s" "[^"]*".*?\n\t\t\)\n'%re.escape(key),p.replace('\\','\\\\'),parent,count=1,flags=re.S)
        return parent
    return s
def pins(symtext):
    """return list of (number,name,x,y,angle,length) for all pins"""
    out=[]
    for m in re.finditer(r'\(pin (\w+) (\w+)\s*\n\s*\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)\s*\n\s*\(length ([-\d.]+)\)\s*\n(?:\s*\(hide yes\)\s*\n)?\s*\(name "([^"]*)".*?\(number "([^"]*)"',symtext,re.S):
        out.append((m.group(8),m.group(7),float(m.group(3)),float(m.group(4)),float(m.group(5)),float(m.group(6))))
    return out
