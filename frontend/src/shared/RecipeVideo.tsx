import {youtubeEmbedUrl} from './youtube';
import {useLanguage} from './LanguageContext';

export default function RecipeVideo({recipeName,youtubeUrl}:{recipeName:string;youtubeUrl?:string|null}){
 const {tr}=useLanguage();
 const embedUrl=youtubeEmbedUrl(youtubeUrl);
 const searchUrl=`https://www.youtube.com/results?search_query=${encodeURIComponent(`${recipeName} recipe cooking instructions`)}`;

 return <section className="mt-6 rounded-2xl bg-white p-4 shadow-sm">
  <h2 className="font-bold">{tr('YouTube video instructions','Видеоинструкция на YouTube')}</h2>
  {embedUrl?<>
   <div className="mt-3 aspect-video overflow-hidden rounded-xl bg-slate-100">
    <iframe title={`YouTube video instructions for ${recipeName}`} src={embedUrl} className="h-full w-full" loading="lazy" referrerPolicy="strict-origin-when-cross-origin" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowFullScreen/>
   </div>
   <a href={youtubeUrl!} target="_blank" rel="noreferrer" className="mt-3 inline-flex min-h-10 items-center text-sm font-semibold text-leaf underline">{tr('Open video on YouTube ↗','Открыть видео на YouTube ↗')}</a>
  </>:<>
   <p className="mt-2 text-sm text-slate-600">{tr('No direct video is linked for this recipe yet.','Для этого рецепта пока нет прямой ссылки на видео.')}</p>
   <a href={searchUrl} target="_blank" rel="noreferrer" className="mt-2 inline-flex min-h-10 items-center font-semibold text-leaf underline">{tr('Find a video instruction on YouTube ↗','Найти видеоинструкцию на YouTube ↗')}</a>
  </>}
 </section>;
}
