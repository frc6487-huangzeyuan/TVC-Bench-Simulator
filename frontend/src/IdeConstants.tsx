import {useMemo,useState} from 'react';
import type {Files} from './IdeEditor';

type Constant={file:string;line:number;name:string;value:string;start:number;end:number;kind:string};
const literal='(?:true|false|[-+]?(?:0[xX][0-9a-fA-F]+|0[bB][01]+|(?:[0-9]+(?:\\.[0-9]*)?|\\.[0-9]+)(?:[eE][-+]?[0-9]+)?)(?:[uU](?:ll|LL|l|L)?|(?:ll|LL|l|L)[uU]?|[fF])?)';
const valid=new RegExp('^'+literal+'$');
const define=new RegExp('^\\s*#\\s*define\\s+([A-Za-z_]\\w*)\\s+('+literal+')\\s*$');
const declaration=new RegExp('^\\s*(?:(?:static|inline)\\s+)*(?:constexpr|const)\\s+(?:(?:unsigned|signed|long|short)\\s+)*[A-Za-z_]\\w*(?:::\\w+)*(?:\\s+const)?\\s+([A-Za-z_]\\w*)\\s*=\\s*('+literal+')\\s*;\\s*$');

// Mask comments without shifting offsets; quotes are retained so comment markers inside strings are harmless.
function stripComments(text:string){
 let out='',block=false,quote='',escape=false;
 for(let i=0;i<text.length;i++){
  const c=text[i],n=text[i+1];
  if(block){if(c==='*'&&n==='/'){out+='  ';i++;block=false;}else out+=c==='\n'?'\n':' ';continue;}
  if(quote){out+=c;if(escape)escape=false;else if(c==='\\')escape=true;else if(c===quote)quote='';continue;}
  if(c==='"'||c==="'"){quote=c;out+=c;continue;}
  if(c==='/'&&n==='*'){out+='  ';i++;block=true;continue;}
  if(c==='/'&&n==='/'){while(i<text.length&&text[i]!=='\n'){out+=' ';i++;}if(i<text.length)out+='\n';continue;}
  out+=c;
 }
 return out;
}
function collect(files:Files){
 const constants:Constant[]=[];
 for(const [file,source] of Object.entries(files)){
  const lines=stripComments(source.text).split('\n');let offset=0;
  lines.forEach((line,index)=>{
   const m=define.exec(line)||declaration.exec(line);
   if(m){const start=offset+line.lastIndexOf(m[2]);constants.push({file,line:index+1,name:m[1],value:m[2],start,end:start+m[2].length,kind:line.trimStart().startsWith('#')?'宏':'常量'});}
   offset+=line.length+1;
  });
 }
 return constants;
}
type Props={files:Files;revision:number;onJump:(file:string,line:number)=>void;onApply:(item:Constant,value:string)=>void};
export default function IdeConstants({files,revision,onJump,onApply}:Props){
 const constants=useMemo(()=>collect(files),[files,revision]);
 const [query,setQuery]=useState(''),[selected,setSelected]=useState(''),[value,setValue]=useState('');
 const filtered=constants.filter(c=>(c.name+' '+c.file).toLowerCase().includes(query.toLowerCase()));
 return <div className="ide-constants">
  <p>识别单行数值和布尔字面量的 #define、const、constexpr；表达式、条件编译和复杂声明不求值。修改仅写入编辑器草稿，保存后生效。</p>
  <input type="search" placeholder="搜索常量或文件" aria-label="搜索常量" value={query} onChange={e=>setQuery(e.target.value)}/>
  <small> {filtered.length} / {constants.length} 项</small>
  {filtered.map(item=>{const key=item.file+':'+item.line+':'+item.name;return <div className="ide-constant" key={key}>
   <button onClick={()=>onJump(item.file,item.line)}>{item.name} = {item.value} <small>{item.kind} · {item.file}:{item.line}</small></button>
   {selected===key?<><input aria-label={'新值 '+item.name} value={value} onChange={e=>setValue(e.target.value)}/><button disabled={!valid.test(value)||((item.value==='true'||item.value==='false')!==(value==='true'||value==='false'))} onClick={()=>{onApply(item,value);setSelected('');}}>应用到草稿</button><button onClick={()=>setSelected('')}>取消</button></>:<button onClick={()=>{setSelected(key);setValue(item.value);}}>修改</button>}
  </div>;})}
 </div>;
}
