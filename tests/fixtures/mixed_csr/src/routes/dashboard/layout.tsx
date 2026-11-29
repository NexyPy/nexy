// @nexy csr
import type { ReactNode } from 'react'

export default function DashboardLayout({ children }: { children?: ReactNode }) {
  return (
    <html lang="en">
      <head>
        <meta charSet="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>Dashboard</title>
      </head>
      <body>{children}</body>
    </html>
  );
}
