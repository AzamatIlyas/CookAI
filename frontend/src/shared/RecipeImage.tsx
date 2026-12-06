import {useState} from 'react';

const FALLBACK_IMAGE='/images/recipe-placeholder.svg';
type Props={src:string|null|undefined;alt:string;className?:string;loading?:'eager'|'lazy'};

export default function RecipeImage({src,alt,className,loading='lazy'}:Props){
 const [failedSrc,setFailedSrc]=useState<string|null>(null);
 const imageSrc=src&&failedSrc!==src?src:FALLBACK_IMAGE;
 return <img src={imageSrc} alt={alt} loading={loading} className={className} onError={()=>{if(src)setFailedSrc(src)}}/>;
}
