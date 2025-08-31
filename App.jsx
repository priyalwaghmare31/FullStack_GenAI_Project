import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button.jsx'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Input } from '@/components/ui/input.jsx'
import { Label } from '@/components/ui/label.jsx'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs.jsx'
import { Users, Brain, BarChart3, Target, Loader2 } from 'lucide-react'
import './App.css'

function App() {
  const [customerData, setCustomerData] = useState({
    age: '',
    annual_income: '',
    spending_score: '',
    gender: ''
  })
  const [prediction, setPrediction] = useState(null)
  const [personas, setPersonas] = useState({})
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  // API base URL - adjust for your backend
  const API_BASE = 'http://localhost:5001/api/segmentation'

  useEffect(() => {
    // Fetch all personas on component mount
    fetchPersonas()
  }, [])

  const fetchPersonas = async () => {
    try {
      const response = await fetch(`${API_BASE}/personas`)
      const data = await response.json()
      setPersonas(data.personas)
    } catch (err) {
      console.error('Error fetching personas:', err)
    }
  }

  const handleInputChange = (field, value) => {
    setCustomerData(prev => ({
      ...prev,
      [field]: value
    }))
  }

  const handlePredict = async () => {
    setLoading(true)
    setError('')
    
    try {
      const response = await fetch(`${API_BASE}/predict`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(customerData)
      })

      if (!response.ok) {
        throw new Error('Failed to get prediction')
      }

      const data = await response.json()
      setPrediction(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const isFormValid = () => {
    return customerData.age && customerData.annual_income && 
           customerData.spending_score && customerData.gender
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-4">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-3 mb-4">
            <Brain className="h-10 w-10 text-indigo-600" />
            <h1 className="text-4xl font-bold text-gray-900">AI Customer Segmentation</h1>
          </div>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Discover customer personas using advanced machine learning algorithms. 
            Input customer data to get personalized insights and marketing strategies.
          </p>
        </div>

        <Tabs defaultValue="predict" className="w-full">
          <TabsList className="grid w-full grid-cols-2 mb-8">
            <TabsTrigger value="predict" className="flex items-center gap-2">
              <Target className="h-4 w-4" />
              Predict Segment
            </TabsTrigger>
            <TabsTrigger value="personas" className="flex items-center gap-2">
              <Users className="h-4 w-4" />
              All Personas
            </TabsTrigger>
          </TabsList>

          <TabsContent value="predict" className="space-y-6">
            <div className="grid md:grid-cols-2 gap-6">
              {/* Input Form */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <BarChart3 className="h-5 w-5" />
                    Customer Information
                  </CardTitle>
                  <CardDescription>
                    Enter customer details to predict their segment and persona
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <Label htmlFor="age">Age</Label>
                      <Input
                        id="age"
                        type="number"
                        placeholder="e.g., 25"
                        value={customerData.age}
                        onChange={(e) => handleInputChange('age', parseInt(e.target.value) || '')}
                      />
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="income">Annual Income (k$)</Label>
                      <Input
                        id="income"
                        type="number"
                        placeholder="e.g., 50"
                        value={customerData.annual_income}
                        onChange={(e) => handleInputChange('annual_income', parseInt(e.target.value) || '')}
                      />
                    </div>
                  </div>
                  
                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <Label htmlFor="spending">Spending Score (1-100)</Label>
                      <Input
                        id="spending"
                        type="number"
                        placeholder="e.g., 75"
                        min="1"
                        max="100"
                        value={customerData.spending_score}
                        onChange={(e) => handleInputChange('spending_score', parseInt(e.target.value) || '')}
                      />
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="gender">Gender</Label>
                      <Select onValueChange={(value) => handleInputChange('gender', value)}>
                        <SelectTrigger>
                          <SelectValue placeholder="Select gender" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="Male">Male</SelectItem>
                          <SelectItem value="Female">Female</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                  </div>

                  {error && (
                    <div className="text-red-600 text-sm bg-red-50 p-3 rounded-lg">
                      {error}
                    </div>
                  )}

                  <Button 
                    onClick={handlePredict} 
                    disabled={!isFormValid() || loading}
                    className="w-full"
                  >
                    {loading ? (
                      <>
                        <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                        Analyzing...
                      </>
                    ) : (
                      'Predict Customer Segment'
                    )}
                  </Button>
                </CardContent>
              </Card>

              {/* Prediction Result */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Users className="h-5 w-5" />
                    Customer Persona
                  </CardTitle>
                  <CardDescription>
                    AI-generated customer segment and marketing insights
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  {prediction ? (
                    <div className="space-y-4">
                      <div className="flex items-center gap-2">
                        <Badge variant="secondary" className="text-lg px-3 py-1">
                          Cluster {prediction.cluster}
                        </Badge>
                      </div>
                      
                      <div>
                        <h3 className="text-xl font-semibold text-indigo-600 mb-2">
                          {prediction.persona.name}
                        </h3>
                        <p className="text-gray-700 mb-4">
                          {prediction.persona.description}
                        </p>
                      </div>

                      <div>
                        <h4 className="font-semibold mb-2">Key Characteristics:</h4>
                        <div className="flex flex-wrap gap-2">
                          {prediction.persona.characteristics.map((char, index) => (
                            <Badge key={index} variant="outline">
                              {char}
                            </Badge>
                          ))}
                        </div>
                      </div>

                      <div className="bg-indigo-50 p-4 rounded-lg">
                        <h4 className="font-semibold text-indigo-800 mb-2">
                          Marketing Strategy:
                        </h4>
                        <p className="text-indigo-700">
                          {prediction.persona.marketing_strategy}
                        </p>
                      </div>
                    </div>
                  ) : (
                    <div className="text-center py-8 text-gray-500">
                      <Users className="h-12 w-12 mx-auto mb-4 opacity-50" />
                      <p>Enter customer information and click "Predict" to see their persona</p>
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="personas" className="space-y-6">
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
              {Object.entries(personas).map(([clusterId, persona]) => (
                <Card key={clusterId} className="hover:shadow-lg transition-shadow">
                  <CardHeader>
                    <div className="flex items-center justify-between">
                      <CardTitle className="text-lg">{persona.name}</CardTitle>
                      <Badge variant="secondary">Cluster {clusterId}</Badge>
                    </div>
                    <CardDescription>{persona.description}</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-3">
                    <div>
                      <h4 className="font-semibold mb-2">Characteristics:</h4>
                      <div className="flex flex-wrap gap-1">
                        {persona.characteristics.map((char, index) => (
                          <Badge key={index} variant="outline" className="text-xs">
                            {char}
                          </Badge>
                        ))}
                      </div>
                    </div>
                    <div className="bg-gray-50 p-3 rounded-lg">
                      <h4 className="font-semibold text-sm mb-1">Marketing Strategy:</h4>
                      <p className="text-sm text-gray-700">{persona.marketing_strategy}</p>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}

export default App

