/**
 * Tiny classname combiner — joins truthy strings with a space.
 * Keeps JSX readable without pulling in a dependency.
 */
export function cn(...classes: Array<string | false | null | undefined>): string {
  return classes.filter(Boolean).join(' ');
}
