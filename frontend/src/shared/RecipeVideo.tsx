import {youtubeEmbedUrl} from './youtube';

export default function RecipeVideo({recipeName,youtubeUrl}:{recipeName:string;youtubeUrl?:string|null}){
 const embedUrl=youtubeEmbedUrl(youtubeUrl);
 const searchUrl=`https://www.youtube.com/results?search_query=${encodeURIComponent(`${recipeName} recipe cooking instructions`)}`;

 return <section className="mt-6 rounded-2xl bg-white p-4 shadow-sm">
  <h2 className="font-bold">YouTube video instructions</h2>
  {embedUrl?<>
   <div className="mt-3 aspect-video overflow-hidden rounded-xl bg-slate-100">
    <iframe title={`YouTube video instructions for ${recipeName}`} src={embedUrl} className="h-full w-full" loading="lazy" referrerPolicy="strict-origin-when-cross-origin" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowFullScreen/>
   </div>
   <a href={youtubeUrl!} target="_blank" rel="noreferrer" className="mt-3 inline-flex min-h-10 items-center text-sm font-semibold text-leaf underline">Open video on YouTube ↗</a>
  </>:<>
   <p className="mt-2 text-sm text-slate-600">No direct video is linked for this recipe yet.</p>
   <a href={searchUrl} target="_blank" rel="noreferrer" className="mt-2 inline-flex min-h-10 items-center font-semibold text-leaf underline">Find a video instruction on YouTube ↗</a>
  </>}
 </section>;
}
