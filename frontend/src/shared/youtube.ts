export function youtubeEmbedUrl(value:string|undefined|null):string|null{
 if(!value)return null;
 try{
  const url=new URL(value);
  const host=url.hostname.toLowerCase();
  let id:string|undefined;
  if(host==='youtu.be')id=url.pathname.split('/').filter(Boolean)[0];
  else if(['youtube.com','www.youtube.com','m.youtube.com'].includes(host))id=url.searchParams.get('v')||url.pathname.match(/^\/(?:embed|shorts)\/([^/]+)/)?.[1];
  if(!id||!/^[A-Za-z0-9_-]{11}$/.test(id))return null;
  return `https://www.youtube-nocookie.com/embed/${id}`;
 }catch{return null}
}
