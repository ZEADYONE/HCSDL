-- counts
SELECT (SELECT count(*) FROM images) AS images, (SELECT count(*) FROM image_features) AS features;

-- layout
SELECT feature_version, min(cardinality(color_vector)) AS color_min,max(cardinality(color_vector)) AS color_max,min(cardinality(texture_vector)) AS texture_min,max(cardinality(texture_vector)) AS texture_max,min(cardinality(shape_vector)) AS shape_min,max(cardinality(shape_vector)) AS shape_max,count(*) AS records FROM image_features GROUP BY feature_version;

-- groups
SELECT species,count(*) AS images FROM images GROUP BY species ORDER BY count(*) DESC,species;

-- sample
SELECT i.id,i.file_name,i.species,f.color_vector[1:5] AS color_first5,f.texture_vector[1:5] AS texture_first5,f.shape_vector[1:5] AS shape_first5 FROM images i JOIN image_features f ON f.image_id=i.id WHERE i.id=1;

-- fingerprint
SELECT count(*),md5(string_agg(md5(row_to_json(t)::text),'' ORDER BY id)) FROM image_features t;

-- constraints
SELECT conname,pg_get_constraintdef(oid) AS definition FROM pg_constraint WHERE conrelid='image_features'::regclass ORDER BY conname;