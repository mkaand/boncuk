export function preferences(value={}) {
    if(!value || typeof value!=='object')value={};
    return {
        size:[75,100,125,150].includes(value.size)?value.size:100,
        activity:['Calm','Normal','Active'].includes(value.activity)?value.activity:'Normal',
        // Monitor indices are transient; never persist across login.
        hidden:value.hidden===true,
        paused:value.paused===true,
        saverEnabled:value.saverEnabled===true,
        saverDelayMinutes:[1,3,5,10,15,30].includes(value.saverDelayMinutes)?value.saverDelayMinutes:5,
        saverKeepAwake:value.saverKeepAwake===true,
        saverLockOnExit:value.saverLockOnExit===true
    };
}
