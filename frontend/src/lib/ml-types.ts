export type ProductivityFeatures = {
  tasksPlanned: number;
  focusHours: number;
  interruptions: number;
  overdueTasks: number;
  estimatedMinutes: number;
  previousCompletionRate: number;
};
export type MlMetrics = {
  modelVersion: string;
  datasetRows: number;
  trainRows: number;
  testRows: number;
  classification: { accuracy: number; f1: number; rocAuc: number; positiveRate: number };
  regression: { maeMinutes: number; rmseMinutes: number; r2: number };
  clustering: { clusters: number; silhouette: number };
  validation: string;
};
export type ProductivityPrediction = {
  completionLikely: boolean;
  completionProbability: number;
  predictedActualMinutes: number;
  cluster: number;
  modelVersion: string;
  disclaimer: string;
};
export type ProductivityExplanation = {
  prediction: ProductivityPrediction;
  baseMinutes: number;
  shapValues: Array<{ feature: string; impactMinutes: number; inputValue: number }>;
  explanation: string;
};
export type ProductivityDatasetSummary = {
  rows: number;
  columns: string[];
  synthetic: boolean;
  seed: number;
  targetRates: { completionLikely: number };
  note: string;
};
export type ProductivityClusters = {
  profiles: Array<{
    cluster: number;
    tasksPlanned: number;
    focusHours: number;
    interruptions: number;
    completionRate: number;
    overdueTasks: number;
  }>;
  note: string;
};
