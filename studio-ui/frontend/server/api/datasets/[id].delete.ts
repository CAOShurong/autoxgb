import { datasetRepository } from '../../database';
import { unlink } from 'fs/promises';

export default defineEventHandler(async (event) => {
  const id = Number(getRouterParam(event, 'id'));
  const dataset = await datasetRepository.findById(id);

  if (!dataset) {
    throw createError({ statusCode: 404, message: 'Dataset not found' });
  }

  // Delete file
  try {
    await unlink(dataset.filepath);
  } catch (e) {
    // File may not exist
  }

  // Delete record
  await datasetRepository.delete(id);

  return { success: true };
});
