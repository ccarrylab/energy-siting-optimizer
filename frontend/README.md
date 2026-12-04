# Energy Siting Optimizer: Frontend

A React + TypeScript + Vite form for the siting API. Enter a site's location and resource data, then view the score, the breakdown, and any notes.

## Development

```bash
npm install
npm run dev        # http://localhost:5173
```

The API must be running on `http://localhost:8000`, or set `VITE_API_URL` in `.env.local` to point elsewhere.

## Scripts

- `npm run dev`: start the Vite dev server
- `npm run lint`: run oxlint
- `npm run build`: type-check and build for production
- `npm run preview`: serve the production build locally
