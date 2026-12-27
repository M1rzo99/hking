import en from '../i18n/en.json';
import ko from '../i18n/ko.json';
import type { Locale } from './types';

export { colors } from './colors';
export type { Difficulty, Locale, Theme } from './types';

export type Messages = typeof ko;

export const messages: Record<Locale, Messages> = { ko, en };
