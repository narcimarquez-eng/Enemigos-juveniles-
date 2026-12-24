import type { EnemyArchetype } from '../types/enemy';

/** Qué le pasa al enemigo cuando el jugador le cae encima. */
export type StompKind = 'aplasta' | 'caparazon' | 'trampolin' | 'rompe' | 'estalla';
export interface Stomp {
  effect: StompKind;
  /** Pisotones que aguanta. */ hits: number;
  /** Velocidad con la que sale despedido el jugador, en metros por segundo. */ bounce: number;
}
const S = (effect: StompKind, hits = 1, bounce = effect === 'trampolin' ? 12 : effect === 'caparazon' ? 8 : 7): Stomp => ({ effect, hits, bounce });

/** Juveniles pensados para juegos de plataformas: bajos, anchos y sin pinchos por arriba. */
export const PISABLES: Partial<Record<EnemyArchetype, Stomp>> = {
  mariquin_v2: S('caparazon'), bellotin_v2: S('aplasta'), nuecin_v2: S('rompe', 2), donutin_v2: S('aplasta'), hamburguin_v2: S('aplasta', 2), quesin_v2: S('aplasta'),
  tamborin_v2: S('trampolin', 3), cojinin_v2: S('trampolin', 3, 10), muellin_v2: S('trampolin', 3, 14), cajin_v2: S('rompe'), barrilin_v2: S('rompe', 2), teterin_v2: S('rompe'),
  macaronin_v2: S('aplasta'), flanin_v2: S('trampolin', 2, 11), escarabin_v2: S('caparazon', 3), cochinin_v2: S('caparazon'), orugin_v2: S('aplasta', 2), almejin_v2: S('caparazon', 2),
  zumbon_v2: S('aplasta'), globin_v2: S('estalla', 1, 9), platillin_v2: S('rompe', 2, 9), sushin_v2: S('aplasta'), latoncin_v2: S('aplasta', 2), armadin_v2: S('caparazon', 2),
  patatin_v2: S('aplasta', 2), tomatin_v2: S('estalla'), babosin_v2: S('aplasta'), huchin_v2: S('rompe', 3), dadin_v2: S('rompe', 2), regalin_v2: S('rompe', 3, 8),
};
export const STOMP_SECONDS = 0.7;
