import { Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import DealsList from './pages/DealsList'
import DealDetail from './pages/DealDetail'
import ScrapingJobs from './pages/ScrapingJobs'
import InvestmentCriteria from './pages/InvestmentCriteria'

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/deals" element={<DealsList />} />
        <Route path="/deals/:id" element={<DealDetail />} />
        <Route path="/scraping" element={<ScrapingJobs />} />
        <Route path="/criteria" element={<InvestmentCriteria />} />
      </Routes>
    </Layout>
  )
}

export default App

