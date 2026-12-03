import { useState } from 'react'
import axios from 'axios'
import './App.css'

interface SitingScore {
  overall_score: number
  resource_score: number
  cost_score: number
  grid_score: number
  recommendation: string
  notes: string[]
}

function App() {
  const [form, setForm] = useState({
    latitude: 39.9526,
    longitude: -75.1652,
    name: 'Philadelphia Area',
    solar_irradiance: 4.6,
    wind_speed: 5.8,
    land_cost_per_acre: 8500,
    grid_distance_km: 12.5,
    project_type: 'solar',
    capacity_mw: 75,
  })

  const [result, setResult] = useState<SitingScore | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value } = e.target
    setForm(prev => ({
      ...prev,
      [name]: name === 'project_type' || name === 'name' ? value : Number(value)
    }))
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const payload = {
        location: {
          latitude: form.latitude,
          longitude: form.longitude,
          name: form.name,
        },
        resource: {
          solar_irradiance: form.solar_irradiance,
          wind_speed: form.wind_speed,
          land_cost_per_acre: form.land_cost_per_acre,
          grid_distance_km: form.grid_distance_km,
        },
        project_type: form.project_type,
        capacity_mw: form.capacity_mw,
      }

      const res = await axios.post<SitingScore>(
        'http://localhost:8000/api/v1/siting/score',
        payload
      )
      setResult(res.data)
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Request failed')
    } finally {
      setLoading(false)
    }
  }

  const getScoreColor = (score: number) => {
    if (score >= 75) return '#16a34a'
    if (score >= 55) return '#2563eb'
    return '#dc2626'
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
            <input type="number" name="capacity_mw" value={form.capacity_mw} onChange={handleChange} />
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
            <input type="number" name="land_cost_per_acre" value={form.land_cost_per_acre} onChange={handleChange} />
          </label>

          <label>
            Distance to Grid (km)
            <input type="number" step="0.1" name="grid_distance_km" value={form.grid_distance_km} onChange={handleChange} />
          </label>

          <button type="submit" disabled={loading}>
            {loading ? 'Scoring...' : 'Score This Site'}
          </button>
        </form>

        <div className="card results">
          <h2>Results</h2>

          {error && <div className="error">{error}</div>}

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
