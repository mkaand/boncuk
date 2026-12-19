export const GITHUB_URL='https://github.com/mkaand/boncuk';
export const STORY='I created this application inspired by my British Shorthair boy, Boncuk, who was born on January 3, 2024.\n\n'+
    'Boncuk is a very special part of my family, bringing love and joy into my life. Every day I spend with him means so much to me.\n\n'+
    'With this little application, I wanted to bring Boncuk onto my screen and share some of the happiness he brings me. I hope he brings a smile to your face, too.\n\n'+
    'I’m so glad you’re in my life, Boncuk. ❤️';
export const CREDITS='Developed with ChatGPT, directed by mkaand.\nFork of DeskLoaf by freakme83.\nMIT source code.';

export function photoSize(width,height,maxWidth,maxHeight){
    if(![width,height,maxWidth,maxHeight].every(x=>Number.isFinite(x)&&x>0))throw Error('Invalid photo dimensions');
    const scale=Math.min(maxWidth/width,maxHeight/height);
    return [Math.max(1,Math.round(width*scale)),Math.max(1,Math.round(height*scale))];
}
export function openGitHub(launch){return launch(GITHUB_URL);}
