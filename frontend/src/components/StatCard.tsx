export default function StatCard({label, value, hint}: {label:string; value:string|number; hint:string}) {
  return <article className="stat"><p>{label}</p><strong>{value}</strong><small>{hint}</small></article>;
}
