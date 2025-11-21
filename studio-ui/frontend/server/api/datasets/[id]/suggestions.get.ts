import { suggestionRepository } from '../../../database';

export default defineEventHandler(async (event) => {
  const id = Number(getRouterParam(event, 'id'));
  return await suggestionRepository.findByDatasetId(id);
});
