import {loadFont as loadLilita} from '@remotion/google-fonts/LilitaOne';
import {loadFont as loadPoppins} from '@remotion/google-fonts/Poppins';

const {fontFamily: displayFont} = loadLilita();
const {fontFamily: uiFont} = loadPoppins('normal', {weights: ['700', '800', '900']});

export {displayFont, uiFont};
