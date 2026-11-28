// @nexy csr
import { Link } from '@nexy/client'

export default function Dashboard() {
  return (
    <main>
      <h1 data-testid="dashboard">Dashboard</h1>
      <Link data-testid="dashboard-home-link" href="/">Home</Link>
    </main>
  );
}
