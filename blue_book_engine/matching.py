"""Dependency-free Aho–Corasick automaton for literal substring dictionaries."""
from collections import deque
import unicodedata
from .tokenization import key

class LiteralIndex:
    def __init__(self,entries):
        self.next=[{}];self.fail=[0];self.out=[[]]
        for phrase,payload in entries:
            state=0
            for char in key(phrase):
                if char not in self.next[state]:
                    self.next[state][char]=len(self.next);self.next.append({});self.fail.append(0);self.out.append([])
                state=self.next[state][char]
            self.out[state].append((len(key(phrase)),payload))
        queue=deque(self.next[0].values())
        while queue:
            state=queue.popleft()
            for char,nxt in self.next[state].items():
                queue.append(nxt);f=self.fail[state]
                while f and char not in self.next[f]:f=self.fail[f]
                self.fail[nxt]=self.next[f].get(char,0)
                self.out[nxt].extend(self.out[self.fail[nxt]])
    def matches(self,text):
        normalized=[];starts=[];ends=[];i=0
        while i<len(text):
            j=i+1
            while j<len(text) and unicodedata.combining(text[j]):j+=1
            for char in key(text[i:j]):normalized.append(char);starts.append(i);ends.append(j)
            i=j
        state=0
        for i,char in enumerate(normalized):
            while state and char not in self.next[state]:state=self.fail[state]
            state=self.next[state].get(char,0)
            for length,payload in self.out[state]:
                yield payload,starts[i-length+1],ends[i]
