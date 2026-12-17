// Extension-local counters, never attribute compositor-wide CPU/RSS to Boncuk.
export function diagnosticSummary(start,end){
    const seconds=(end.time-start.time)/1000000;
    if(!(seconds>0)||end.ticks<start.ticks||end.draws<start.draws)throw Error('Invalid diagnostic interval');
    return {seconds,ticks:(end.ticks-start.ticks)/seconds,draws:(end.draws-start.draws)/seconds};
}
