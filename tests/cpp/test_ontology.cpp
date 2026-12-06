#include <string>
#include "core/symbolic/ontology.hpp"
#include <gtest/gtest.h>

using namespace ai_eval::symbolic;

static Ontology make_onto() {
    Ontology o;
    o.add_class("Imovel");
    o.add_class("Moradia", "Imovel");
    o.add_class("Apartamento", "Imovel");
    o.add_class("Numero");
    o.add_property("temQuartos", "Imovel", "Numero");
    return o;
}

TEST(Ontology, SubclassTransitive) {
    Ontology o = make_onto();
    EXPECT_TRUE(o.is_subclass_of("Moradia", "Imovel"));
    EXPECT_TRUE(o.is_subclass_of("Moradia", "Moradia"));
    EXPECT_FALSE(o.is_subclass_of("Numero", "Imovel"));
}

TEST(Ontology, ValidTriple) {
    Ontology o = make_onto();
    EXPECT_TRUE(o.validate_triple("Moradia", "temQuartos", "Numero"));
    EXPECT_TRUE(o.validate_triple("Apartamento", "temQuartos", "Numero"));
}

TEST(Ontology, InvalidTripleDomain) {
    Ontology o = make_onto();
    EXPECT_FALSE(o.validate_triple("Numero", "temQuartos", "Numero"));
    EXPECT_NE(o.last_error().find("domínio"), std::string::npos);
}

TEST(Ontology, UnknownProperty) {
    Ontology o = make_onto();
    EXPECT_FALSE(o.validate_triple("Moradia", "inexistente", "Numero"));
    EXPECT_NE(o.last_error().find("desconhecida"), std::string::npos);
}
