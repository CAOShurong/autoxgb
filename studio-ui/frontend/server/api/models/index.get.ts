import { modelRepository } from '../../database';

export default defineEventHandler(async () => {
  return await modelRepository.findAll();
});
