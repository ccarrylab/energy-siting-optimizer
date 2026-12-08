import { useState } from 'react'
import axios from 'axios'
import './App.css'

const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

interface SitingScore {
  overall_score: number
  resource_score: number
  cost_score: number
  grid_score: number
  recommendation: string
  notes: string[]
}

// Form values stay as strings while editing so an empty field can be
// reported as missing instead of silently becoming 0.
interface FormState {
  name: string
  project_type: string
  latitude: string
  longitude: string
  capacity_mw: string
  solar_irradiance: string
  wind_speed: string
  land_cost_per_acre: string
  grid_distance_km: string
}

const INITIAL_FORM: FormState = {
  name: 'Philadelphia Area',
  project_type: 'solar',
  latitude: '39.9526',
  longitude: '-75.1652',
  capacity_mw: '75',
  solar_irradiance: '4.6',
  wind_speed: '5.8',
  land_cost_per_acre: '8500',
  grid_distance_km: '12.5',
}

// Thresholds mirror backend/app/services/optimizer.py (STRONG_CANDIDATE_MIN, MODERATE_CANDIDATE_MIN).
const STRONG_MIN = 75
const MODERATE_MIN = 55
const COLOR_STRONG = '#16a34a'
const COLOR_MODERATE = '#2563eb'
const COLOR_LOW = '#dc2626'

const NUMERIC_LABELS: Record<Exclude<keyof FormState, 'name' | 'project_type'>, string> = {
  latitude: 'Latitude',
  longitude: 'Longitude',
  capacity_mw: 'Capacity (MW)',
  solar_irradiance: 'Solar irradiance',
  wind_speed: 'Wind speed',
  land_cost_per_acre: 'Land cost',
  grid_distance_km: 'Distance to grid',
}

// FastAPI returns validation errors as a list: [{ loc: ['body', 'field'], msg: '...' }]
interface ValidationIssue {
  loc?: unknown[]
  msg?: unknown
}

function formatApiError(detail: unknown): string {
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail
      .map((issue: ValidationIssue) => {
        const field = Array.isArray(issue?.loc) ? issue.loc.slice(1).join('.') : ''
        const msg = typeof issue?.msg === 'string' ? issue.msg : 'is invalid'
        return field ? `${field}: ${msg}` : msg
      })
      .join('; ')
  }
  return 'The request failed. Check the values and try again.'
}

type BuildResult = { payload: object } | { error: string }

// Returns the payload, or an error message for the first field that is blank or not a number.
function buildPayload(form: FormState): BuildResult {
  const numbers: Record<string, number> = {}
  for (const key of Object.keys(NUMERIC_LABELS) as (keyof typeof NUMERIC_LABELS)[]) {
    const raw = form[key].trim()
    if (raw === '') return { error: `${NUMERIC_LABELS[key]} is required.` }
    const value = Number(raw)
    if (!Number.isFinite(value)) return { error: `${NUMERIC_LABELS[key]} must be a number.` }
    numbers[key] = value
  }

  return {
    payload: {
      location: {
        latitude: numbers.latitude,
        longitude: numbers.longitude,
        name: form.name,
      },
      resource: {
        solar_irradiance: numbers.solar_irradiance,
        wind_speed: numbers.wind_speed,
        land_cost_per_acre: numbers.land_cost_per_acre,
        grid_distance_km: numbers.grid_distance_km,
      },
      project_type: form.project_type,
      capacity_mw: numbers.capacity_mw,
    },
  }
}

function App() {
  const [form, setForm] = useState<FormState>(INITIAL_FORM)
  const [result, setResult] = useState<SitingScore | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value } = e.target
    setForm(prev => ({ ...prev, [name]: value }))
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setResult(null)
    setError(null)

    const built = buildPayload(form)
    if ('error' in built) {
      setError(built.error)
      return
    }

    setLoading(true)
    try {
      const res = await axios.post<SitingScore>(
        `${API_URL}/api/v1/siting/score`,
        built.payload
      )
      setResult(res.data)
    } catch (err) {
      if (axios.isAxiosError(err)) {
        setError(
          err.response
            ? formatApiError((err.response.data as { detail?: unknown } | undefined)?.detail)
            : `Could not reach the API at ${API_URL}.`
        )
      } else {
        setError('Something unexpected went wrong.')
      }
    } finally {
      setLoading(false)
    }
  }

  const getScoreColor = (score: number) => {
    if (score >= STRONG_MIN) return COLOR_STRONG
    if (score >= MODERATE_MIN) return COLOR_MODERATE
    return COLOR_LOW
  }

  return (
    <div className="container">
      <header>
        <h1>Energy Siting Optimizer</h1>
        <p>Prototype for renewable energy project evaluation</p>
      </header>

      <div className="grid">
        <form onSubmit={handleSubmit} className="card">
          <h2>Site Parameters</h2>

          <label>
            Location Name
            <input name="name" value={form.name} onChange={handleChange} />
          </label>

          <div className="row">
            <label>
              Latitude
              <input type="number" step="any" name="latitude" value={form.latitude} onChange={handleChange} />
            </label>
            <label>
              Longitude
              <input type="number" step="any" name="longitude" value={form.longitude} onChange={handleChange} />
            </label>
          </div>

          <label>
            Project Type
            <select name="project_type" value={form.project_type} onChange={handleChange}>
              <option value="solar">Solar</option>
              <option value="wind">Wind</option>
              <option value="hybrid">Hybrid</option>
            </select>
          </label>

          <label>
            Capacity (MW)
            <input type="number" step="any" name="capacity_mw" value={form.capacity_mw} onChange={handleChange} />
          </label>

          <h3>Resource Data</h3>

          <label>
            Solar Irradiance (kWh/m²/day)
            <input type="number" step="0.1" name="solar_irradiance" value={form.solar_irradiance} onChange={handleChange} />
          </label>

          <label>
            Wind Speed (m/s)
            <input type="number" step="0.1" name="wind_speed" value={form.wind_speed} onChange={handleChange} />
          </label>

          <label>
            Land Cost ($/acre)
            <input type="number" step="any" name="land_cost_per_acre" value={form.land_cost_per_acre} onChange={handleChange} />
          </label>

          <label>
            Distance to Grid (km)
            <input type="number" step="0.1" name="grid_distance_km" value={form.grid_distance_km} onChange={handleChange} />
          </label>

          <button type="submit" disabled={loading}>
            {loading ? 'Scoring...' : 'Score This Site'}
          </button>
        </form>

        <div className="card results" aria-live="polite">
          <h2>Results</h2>

          {error && <div className="error" role="alert">{error}</div>}

          {!result && !error && (
            <p className="placeholder">Submit a site to see the scoring breakdown.</p>
          )}

          {result && (
            <>
              <div className="score-big">
                <span className="number" style={{ color: getScoreColor(result.overall_score) }}>
                  {result.overall_score}
                </span>
                <span className="label">Overall Score</span>
              </div>

              <p className="recommendation">{result.recommendation}</p>

              <div className="breakdown">
                <div>
                  <span>Resource</span>
                  <strong>{result.resource_score}</strong>
                </div>
                <div>
                  <span>Cost</span>
                  <strong>{result.cost_score}</strong>
                </div>
                <div>
                  <span>Grid</span>
                  <strong>{result.grid_score}</strong>
                </div>
              </div>

              {result.notes.length > 0 && (
                <div className="notes">
                  <h4>Notes</h4>
                  <ul>
                    {result.notes.map((note, i) => (
                      <li key={i}>{note}</li>
                    ))}
                  </ul>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  )
}

export default App
