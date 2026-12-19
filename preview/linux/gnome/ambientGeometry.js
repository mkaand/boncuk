// The blur must never extend outside the compositor-reported work area.
export function workArea(monitor, available) {
    if (![monitor,available].every(r=>r && [r.x,r.y,r.width,r.height].every(Number.isFinite)
        && r.width>0 && r.height>0)) throw Error('Invalid display work area');
    const x=Math.max(monitor.x,available.x), y=Math.max(monitor.y,available.y);
    const width=Math.min(monitor.x+monitor.width,available.x+available.width)-x;
    const height=Math.min(monitor.y+monitor.height,available.y+available.height)-y;
    if(width<=0||height<=0)throw Error('Empty display work area');
    return {x,y,width,height};
}
