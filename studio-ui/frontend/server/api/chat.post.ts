import { chatRepository, datasetRepository, initializeDatabase } from '../database';

export default defineEventHandler(async (event) => {
  await initializeDatabase();

  const body = await readBody(event);
  const config = useRuntimeConfig();

  // Save user message
  await chatRepository.create({
    sessionId: body.sessionId,
    role: 'user',
    content: body.message,
  });

  // Get dataset path if provided
  let datasetPath = null;
  let datasetName = null;
  if (body.context?.datasetId) {
    const dataset = await datasetRepository.findById(body.context.datasetId);
    if (dataset) {
      datasetPath = dataset.filepath;
      datasetName = dataset.name;
    }
  }

  try {
    // Call ML API for chat
    const mlApiUrl = config.mlApiUrl || 'http://localhost:8000';
    const response = await $fetch(`${mlApiUrl}/chat`, {
      method: 'POST',
      body: {
        message: body.message,
        context: {
          dataset_path: datasetPath,
          dataset_name: datasetName,
          target_column: body.context?.targetColumn,
          timestamp_column: body.context?.timestampColumn,
        },
      },
    });

    // Save assistant response
    await chatRepository.create({
      sessionId: body.sessionId,
      role: 'assistant',
      content: response.message,
      intent: response.intent,
      metadata: JSON.stringify({ actions: response.actions }),
    });

    return response;
  } catch (error: any) {
    // Fallback response if ML API is not available
    const fallbackMessage = generateFallbackResponse(body.message);

    await chatRepository.create({
      sessionId: body.sessionId,
      role: 'assistant',
      content: fallbackMessage,
    });

    return {
      message: fallbackMessage,
      actions: [],
    };
  }
});

function generateFallbackResponse(message: string): string {
  const lowerMessage = message.toLowerCase();

  if (lowerMessage.includes('train') || lowerMessage.includes('model')) {
    return "To train a model, please go to the Training page and configure your settings. You'll need to select a dataset and target column first.";
  }

  if (lowerMessage.includes('analyze') || lowerMessage.includes('data')) {
    return "I can help you analyze your dataset. Please upload a dataset first, then I'll be able to provide insights and suggestions.";
  }

  if (lowerMessage.includes('help')) {
    return "I can help you with:\n- Training models (classification, regression, forecasting)\n- Analyzing datasets\n- Getting suggestions for improvement\n- Understanding your data\n\nWhat would you like to do?";
  }

  return "I understand you're asking about your data. Could you please be more specific? You can ask me to analyze your dataset, train a model, or provide suggestions.";
}
