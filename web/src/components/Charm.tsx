// One transparent 4×4 texture. Labels come from the controls that own each miniature.
const charms = [
  'brand',
  'dashboard',
  'motivation',
  'trends',
  'records',
  'training',
  'coach',
  'profiles',
  'settings',
  'steps',
  'water',
  'streak',
  'goals',
  'consistency',
  'best',
  'weather',
] as const;

export function Charm({ name }: { name: (typeof charms)[number] }) {
  const index = charms.indexOf(name);
  const position = (slot: number) => String((slot * 100) / 3) + '%';
  return (
    <span
      className="charm"
      aria-hidden="true"
      style={{
        backgroundPosition: position(index % 4) + ' ' + position(Math.floor(index / 4)),
      }}
    />
  );
}
