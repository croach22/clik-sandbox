create table if not exists user_type
(
    id   serial
        primary key,
    name varchar(255)
);

insert into user_type (name) VALUES ('customer');

create table if not exists users
(
    id                serial
        primary key,
    first_name        varchar(255),
    last_name         varchar(255),
    email             varchar(255),
    phone_number      varchar(255),
    profile_photo_key varchar(255),
    user_type_id      integer   not null
        references user_type,
    created_time      timestamp not null,
    modified_time     timestamp,
    profile_face_id   varchar(255)
        constraint unique_face_id
            unique,
    sub               varchar,
    user_pool         varchar
);

create table if not exists events
(
    id              serial
        primary key,
    name            varchar,
    type            varchar,
    event_time      timestamp,
    created_time    timestamp,
    cover_photo_url varchar(255),
    displayable     boolean default true,
    location        varchar
);

create table if not exists albums
(
    id           serial
        primary key,
    name         varchar,
    event_id     integer
        references events,
    created_time timestamp
);

create table if not exists photos
(
    id           serial
        primary key,
    album_id     integer
        references albums,
    created_time timestamp,
    user_id      integer
        references users
);

create table if not exists delivery_status
(
    id   serial
        primary key,
    name varchar(255)
);

create table if not exists face_matches
(
    id               serial
        primary key,
    face_id          varchar(255),
    photo_id         integer
        references photos,
    match_confidence double precision,
    delivery_status  integer
        references delivery_status,
    created_time     timestamp,
    user_id          integer
        references users
);

create table if not exists event_registrations
(
    id           serial
        primary key,
    event_id     integer
        references events,
    user_id      integer
        references users,
    created_time timestamp,
    access_level varchar(255) default 'read',
    constraint registration_unique
        unique (user_id, event_id)
);

insert into delivery_status (id, name)
values (1, 'created'),
       (2, 'sent'),
       (3, 'viewed'),
       (4, 'send_failed'),
       (5, 'ignored');