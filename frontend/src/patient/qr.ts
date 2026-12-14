import jsQR from 'jsqr';
export const opaqueTag=(value:string)=>/^[A-Za-z0-9_-]{32,128}$/.test(value);
// All pixels stay local. A bounded canvas also bounds each synchronous jsQR pass.
export function decodePixels(source:CanvasImageSource,width:number,height:number):string|null {
 if(!width||!height)return null;
 const scale=Math.min(1,1024/Math.max(width,height)),canvas=document.createElement('canvas');
 canvas.width=Math.max(1,Math.round(width*scale));canvas.height=Math.max(1,Math.round(height*scale));
 try{const ctx=canvas.getContext('2d',{willReadFrequently:true});if(!ctx)throw Error('CANVAS_UNAVAILABLE');ctx.drawImage(source,0,0,canvas.width,canvas.height);const pixels=ctx.getImageData(0,0,canvas.width,canvas.height);return jsQR(pixels.data,pixels.width,pixels.height,{inversionAttempts:'attemptBoth'})?.data??null}finally{canvas.width=canvas.height=0}
}
// Read dimensions before browser decompression; deliberately only PNG/JPEG.
export function imageDimensions(bytes:Uint8Array):[number,number]{
 const v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
 if(bytes.length>=24&&[137,80,78,71,13,10,26,10].every((n,i)=>bytes[i]===n)&&v.getUint32(12)===0x49484452)return [v.getUint32(16),v.getUint32(20)];
 if(bytes[0]===255&&bytes[1]===216){let p=2;while(p+4<=bytes.length){if(bytes[p++]!==255)break;while(bytes[p]===255)p++;const marker=bytes[p++];if(marker===217||marker===218)break;const size=v.getUint16(p);if(size<2||p+size>bytes.length)break;if([192,193,194,195,197,198,199,201,202,203,205,206,207].includes(marker)&&size>=8)return [v.getUint16(p+5),v.getUint16(p+3)];p+=size;}}
 throw Error('UNSUPPORTED_IMAGE');
}
export async function decodePhoto(file:File):Promise<string>{
 if(!['image/png','image/jpeg'].includes(file.type)||file.size>5*1024*1024||file.size===0)throw Error('INVALID_IMAGE');
 const [width,height]=imageDimensions(new Uint8Array(await file.arrayBuffer()));
 if(!width||!height||width>8192||height>8192||width*height>16000000)throw Error('IMAGE_TOO_LARGE');
 const url=URL.createObjectURL(file),img=new Image();let timer:ReturnType<typeof setTimeout>|undefined;
 try{await new Promise<void>((resolve,reject)=>{timer=setTimeout(()=>reject(Error('IMAGE_TIMEOUT')),10000);img.onload=()=>resolve();img.onerror=()=>reject(Error('INVALID_IMAGE'));img.src=url});if(img.naturalWidth*img.naturalHeight>16000000||Math.max(img.naturalWidth,img.naturalHeight)>8192)throw Error('IMAGE_TOO_LARGE');const value=decodePixels(img,img.naturalWidth,img.naturalHeight);if(!value||!opaqueTag(value))throw Error('INVALID_TAG');return value}finally{clearTimeout(timer);img.onload=img.onerror=null;img.src='';URL.revokeObjectURL(url)}
}
