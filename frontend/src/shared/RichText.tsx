import type {ReactNode} from 'react';

function inline(text:string):ReactNode[]{
 // AI responses sometimes contain unmatched Markdown asterisks. Strip the
 // emphasis markers while keeping their text so they can never leak to UI.
 const clean=text.replace(/\*\*(.*?)\*\*/g,'$1').replace(/\*(.*?)\*/g,'$1').replace(/\*/g,'');
 const parts=clean.split(/(`[^`]+`)/g);
 return parts.filter(Boolean).map((part,index)=>{
  if(part.startsWith('`')&&part.endsWith('`'))return <code key={index} className="rounded bg-black/5 px-1">{part.slice(1,-1)}</code>;
  return part;
 });
}

export default function RichText({text}:{text:string}){
 const lines=text.replace(/\r/g,'').split('\n');
 return <div className="space-y-2">
  {lines.map((raw,index)=>{
   const line=raw.trim();if(!line)return null;
   if(/^\|.*\|$/.test(line)){
    if(/^[|\s:-]+$/.test(line))return null;
    return <p key={index}>{inline(line.split('|').map(cell=>cell.trim()).filter(Boolean).join(' · '))}</p>;
   }
   const bullet=line.match(/^(?:[-*•]|\d+[.)])\s+(.+)$/);
   if(bullet)return <p key={index} className="pl-3">• {inline(bullet[1])}</p>;
   const heading=line.match(/^#{1,3}\s+(.+)$/);
   if(heading)return <p key={index} className="font-semibold">{inline(heading[1])}</p>;
   return <p key={index}>{inline(line)}</p>;
  })}
 </div>;
}
