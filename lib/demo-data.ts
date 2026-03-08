export type Priority = 'High' | 'Medium' | 'Low'
export type Status = 'Pending' | 'Sent to Authority' | 'Resolved'
export type Category =
  | 'Pothole'
  | 'Garbage'
  | 'Broken Streetlight'
  | 'Waterlogging'
  | 'Damaged Road'

export interface Issue {
  id: string
  image: string
  category: Category
  priority: Priority
  status: Status
  location: string
  description: string
  confidence: number
  reportedAt: string
}

export const DEMO_ISSUES: Issue[] = [
  {
    id: 'ISS-001',
    image: '/images/pothole.jpg',
    category: 'Pothole',
    priority: 'High',
    status: 'Sent to Authority',
    location: 'MG Road, Bengaluru',
    description: 'Large pothole causing traffic disruption near the junction.',
    confidence: 94,
    reportedAt: '2025-03-07T08:30:00Z',
  },
  {
    id: 'ISS-002',
    image: '/images/garbage.jpg',
    category: 'Garbage',
    priority: 'Medium',
    status: 'Pending',
    location: 'Sector 21, Noida',
    description: 'Overflowing garbage bin near residential apartments.',
    confidence: 89,
    reportedAt: '2025-03-07T10:15:00Z',
  },
  {
    id: 'ISS-003',
    image: '/images/streetlight.jpg',
    category: 'Broken Streetlight',
    priority: 'Low',
    status: 'Resolved',
    location: 'Park Street, Kolkata',
    description: 'Three consecutive streetlights not functioning after sunset.',
    confidence: 91,
    reportedAt: '2025-03-06T19:45:00Z',
  },
  {
    id: 'ISS-004',
    image: '/images/waterlogging.jpg',
    category: 'Waterlogging',
    priority: 'High',
    status: 'Pending',
    location: 'Andheri West, Mumbai',
    description: 'Severe waterlogging blocking vehicle and pedestrian access.',
    confidence: 97,
    reportedAt: '2025-03-08T06:00:00Z',
  },
  {
    id: 'ISS-005',
    image: '/images/road.jpg',
    category: 'Damaged Road',
    priority: 'Medium',
    status: 'Sent to Authority',
    location: 'Ring Road, Delhi',
    description: 'Road surface severely damaged over a 20-meter stretch.',
    confidence: 86,
    reportedAt: '2025-03-07T14:20:00Z',
  },
]
