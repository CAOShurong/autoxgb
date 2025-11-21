import { datasetRepository, initializeDatabase } from '../../database';
import { readMultipartFormData } from 'h3';
import { writeFile, mkdir } from 'fs/promises';
import { join } from 'path';

export default defineEventHandler(async (event) => {
  // Initialize database
  await initializeDatabase();

  const formData = await readMultipartFormData(event);
  if (!formData) {
    throw createError({ statusCode: 400, message: 'No form data' });
  }

  // Extract fields
  const fileField = formData.find(f => f.name === 'file');
  const nameField = formData.find(f => f.name === 'name');
  const descriptionField = formData.find(f => f.name === 'description');

  if (!fileField || !fileField.data) {
    throw createError({ statusCode: 400, message: 'No file uploaded' });
  }

  const filename = fileField.filename || 'dataset.csv';
  const name = nameField?.data?.toString() || filename.replace(/\.[^/.]+$/, '');
  const description = descriptionField?.data?.toString() || '';

  // Create data directory
  const dataDir = join(process.cwd(), 'data', 'datasets');
  await mkdir(dataDir, { recursive: true });

  // Save file
  const filepath = join(dataDir, `${Date.now()}_${filename}`);
  await writeFile(filepath, fileField.data);

  // Parse CSV to get metadata (basic parsing)
  const content = fileField.data.toString();
  const lines = content.split('\n').filter(l => l.trim());
  const headers = lines[0].split(',').map(h => h.trim().replace(/"/g, ''));
  const rows = lines.length - 1;

  // Detect column types (simplified)
  const columnTypes: Record<string, string> = {};
  if (lines.length > 1) {
    const firstRow = lines[1].split(',');
    headers.forEach((header, i) => {
      const value = firstRow[i]?.trim().replace(/"/g, '');
      if (!isNaN(Number(value)) && value !== '') {
        columnTypes[header] = value.includes('.') ? 'float64' : 'int64';
      } else {
        columnTypes[header] = 'object';
      }
    });
  }

  // Create dataset record
  const dataset = await datasetRepository.create({
    name,
    filename,
    filepath,
    rows,
    columns: headers.length,
    columnNames: JSON.stringify(headers),
    columnTypes: JSON.stringify(columnTypes),
    fileSize: fileField.data.length,
    description: description || undefined,
  });

  return dataset;
});
