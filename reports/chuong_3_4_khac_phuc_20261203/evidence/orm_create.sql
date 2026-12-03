CREATE TABLE images (
	id SERIAL NOT NULL, 
	file_name VARCHAR(512) NOT NULL, 
	file_path VARCHAR(2048) NOT NULL, 
	processed_path VARCHAR(2048) NOT NULL, 
	species VARCHAR(255), 
	width INTEGER NOT NULL, 
	height INTEGER NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (id)
);

CREATE UNIQUE INDEX ix_images_file_path ON images (file_path);

CREATE INDEX ix_images_species ON images (species);

CREATE TABLE image_features (
	id SERIAL NOT NULL, 
	image_id INTEGER NOT NULL, 
	color_vector REAL[] NOT NULL, 
	texture_vector REAL[] NOT NULL, 
	shape_vector REAL[] NOT NULL, 
	feature_version VARCHAR(32) NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_color_vector_dimensions CHECK (array_ndims(color_vector) = 1 AND cardinality(color_vector) = 504), 
	CONSTRAINT ck_texture_vector_dimensions CHECK (array_ndims(texture_vector) = 1 AND cardinality(texture_vector) = 46), 
	CONSTRAINT ck_shape_vector_dimensions CHECK (array_ndims(shape_vector) = 1 AND cardinality(shape_vector) = 2987), 
	FOREIGN KEY(image_id) REFERENCES images (id) ON DELETE CASCADE
);

CREATE INDEX ix_image_features_feature_version ON image_features (feature_version);

CREATE UNIQUE INDEX ix_image_features_image_id ON image_features (image_id);