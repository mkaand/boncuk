// Straight RGBA input, premultiplied interpolation, straight RGBA output.
export function blend(a,b,t,out) {
    if(a.length!==b.length || a.length!==out.length || a.length%4 || !Number.isFinite(t)) throw Error('Invalid blend');
    if(t<=0){out.set(a);return out;}
    if(t>=1){out.set(b);return out;}
    const k=t*t*(3-2*t), j=1-k;
    for(let i=0;i<a.length;i+=4){
        const aa=a[i+3]*j, ba=b[i+3]*k, alpha=aa+ba;
        out[i+3]=Math.round(alpha);
        if(out[i+3]===0){out[i]=out[i+1]=out[i+2]=0;continue;}
        for(let c=0;c<3;c++)out[i+c]=Math.round((a[i+c]*aa+b[i+c]*ba)/alpha);
    }
    return out;
}
